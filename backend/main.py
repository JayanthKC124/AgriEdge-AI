"""
AgriEdge AI - offline FastAPI backend.

Serves the website (frontend/) and the JSON API:
    GET  /api/status          which models are loaded, mode, versions
    POST /api/disease         leaf image  -> disease + advice + timing
    POST /api/yield           soil/weather -> yield forecast + advice
    GET  /api/crops           crops + ideal conditions
    GET  /api/live-metrics    CPU / RAM / rolling latency
    GET  /api/benchmark       saved FP32 vs INT8 results
    POST /api/benchmark/run   run the FP32 vs INT8 benchmark now

Run:  python run.py     (or)   uvicorn backend.main:app --port 8000
Nothing here needs the internet.
"""
import json
import os
import platform
import subprocess
import sys
import time
from collections import deque
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Optional

import cv2
import numpy as np
import psutil
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

sys.path.insert(0, str(Path(__file__).resolve().parent))
import knowledge  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]
MODELS = Path(os.environ.get("AGRI_MODELS", ROOT / "models"))
FRONTEND = ROOT / "frontend"

MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)
MAX_UPLOAD = 10 * 1024 * 1024

STARTED = time.time()


# ----------------------------------------------------------------------------
# Model loading
# ----------------------------------------------------------------------------
class State:
    sessions: dict = {}          # "int8" / "fp32" -> onnxruntime session
    input_names: dict = {}
    classes: list = []
    preprocess: str = "imagenet"
    booster = None
    yield_meta: dict = {}
    disease_latency = deque(maxlen=50)
    yield_latency = deque(maxlen=50)
    n_disease = 0
    n_yield = 0


S = State()


def load_models():
    import onnxruntime as ort

    S.sessions, S.input_names = {}, {}
    cfg_path = MODELS / "model_config.json"
    if cfg_path.exists():
        S.preprocess = json.loads(cfg_path.read_text()).get("preprocess", "imagenet")
    cls_path = MODELS / "classes.json"
    S.classes = json.loads(cls_path.read_text()) if cls_path.exists() else []

    for key, fname in (("int8", "leaf_int8.onnx"), ("fp32", "leaf_fp32.onnx")):
        p = MODELS / fname
        if p.exists() and S.classes:
            try:
                so = ort.SessionOptions()
                so.log_severity_level = 3
                sess = ort.InferenceSession(str(p), so, providers=["CPUExecutionProvider"])
                name = sess.get_inputs()[0].name
                dummy = np.zeros((1, 3, 224, 224), dtype=np.float32)
                sess.run(None, {name: dummy})  # warm-up
                S.sessions[key], S.input_names[key] = sess, name
                print(f"[vision] loaded {fname}")
            except Exception as e:  # keep server alive even if a model is broken
                print(f"[vision] could not load {fname}: {e}")

    yp, ym = MODELS / "yield_lgbm.txt", MODELS / "yield_meta.json"
    if yp.exists() and ym.exists():
        import lightgbm as lgb
        S.booster = lgb.Booster(model_file=str(yp))
        S.yield_meta = json.loads(ym.read_text())
        print("[yield] loaded LightGBM model")
    else:
        print("[yield] model missing - run: python tabular/train_lgbm.py")


@asynccontextmanager
async def lifespan(_app):
    load_models()
    yield


# docs_url/redoc_url off: the built-in Swagger page loads files from a CDN, which would break "fully offline"
app = FastAPI(title="AgriEdge AI", version="1.0", lifespan=lifespan, docs_url=None, redoc_url=None)


# ----------------------------------------------------------------------------
# Image helpers
# ----------------------------------------------------------------------------
def decode_image(raw: bytes) -> np.ndarray:
    arr = np.frombuffer(raw, np.uint8)
    img = cv2.imdecode(arr, cv2.IMREAD_COLOR)
    if img is None:
        raise HTTPException(400, "Could not read this image. Please upload a JPG or PNG photo.")
    return img


def preprocess(img_bgr: np.ndarray) -> np.ndarray:
    img = cv2.resize(img_bgr, (224, 224), interpolation=cv2.INTER_AREA)
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
    if S.preprocess == "imagenet":
        img = (img - MEAN) / STD
    return np.ascontiguousarray(img.transpose(2, 0, 1)[None])


def softmax(x: np.ndarray) -> np.ndarray:
    e = np.exp(x - x.max())
    return e / e.sum()


def leaf_ratio(img_bgr: np.ndarray) -> float:
    """Fraction of pixels that look like plant material (green / yellow / brown)."""
    small = cv2.resize(img_bgr, (96, 96))
    hsv = cv2.cvtColor(small, cv2.COLOR_BGR2HSV)
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    plant = ((h >= 10) & (h <= 95) & (s > 35) & (v > 35))
    return float(plant.mean())


def pretty(label: str) -> str:
    crop, cond = knowledge.normalize(label)
    cond = cond.replace("  ", " ").strip().capitalize()
    return f"{crop} - {cond}" if cond else crop


def run_onnx(key: str, tensor: np.ndarray):
    sess, name = S.sessions[key], S.input_names[key]
    t0 = time.perf_counter()
    out = sess.run(None, {name: tensor})[0][0].astype(np.float64)
    ms = (time.perf_counter() - t0) * 1000
    if out.min() >= 0 and abs(out.sum() - 1.0) < 1e-2:   # model already outputs probabilities
        probs = out
    else:
        probs = softmax(out)
    return probs, ms


def demo_analyse(img_bgr: np.ndarray):
    """
    NO trained model installed: rough colour analysis so the website can still be
    demonstrated. This is NOT a real diagnosis. Reported as demo=True everywhere.
    """
    small = cv2.resize(img_bgr, (160, 160))
    hsv = cv2.cvtColor(small, cv2.COLOR_BGR2HSV)
    h, s, v = hsv[..., 0], hsv[..., 1], hsv[..., 2]
    green = (h >= 35) & (h <= 90) & (s > 40) & (v > 40)
    plant = (h >= 8) & (h <= 95) & (s > 35) & (v > 35)
    brown_yellow = (h >= 8) & (h < 35) & (s > 50) & (v > 40)
    dark = (v < 70) & (s > 30)
    n_plant = max(int(plant.sum()), 1)
    bad = float((brown_yellow | dark)[plant | dark].mean()) if n_plant > 10 else 0.0
    if bad < 0.06:
        label, conf = "Demo___healthy", 0.5 + 0.4 * (1 - bad / 0.06)
    else:
        label, conf = "Demo___Possible_infection", min(0.95, 0.5 + bad)
    other = "Demo___Possible_infection" if label.endswith("healthy") else "Demo___healthy"
    probs = [(label, conf), (other, 1 - conf)]
    return probs


# ----------------------------------------------------------------------------
# Disease endpoint
# ----------------------------------------------------------------------------
@app.post("/api/disease")
def predict_disease(
    file: UploadFile = File(...),
    model: str = Form("auto"),
    compare: bool = Form(False),
):
    raw = file.file.read(MAX_UPLOAD + 1)
    if len(raw) > MAX_UPLOAD:
        raise HTTPException(413, "Image is too large (max 10 MB).")
    t_all = time.perf_counter()
    img = decode_image(raw)
    warnings = []

    t0 = time.perf_counter()
    ratio = leaf_ratio(img)
    mode = None

    if S.sessions:
        mode = model if model in S.sessions else ("int8" if "int8" in S.sessions else "fp32")
        if model not in ("auto", mode):
            warnings.append(f"{model.upper()} model not installed - used {mode.upper()} instead.")
        tensor = preprocess(img)
        pre_ms = (time.perf_counter() - t0) * 1000
        probs, inf_ms = run_onnx(mode, tensor)
        order = np.argsort(probs)[::-1][:3]
        preds = [{"label": S.classes[i], "name": pretty(S.classes[i]), "confidence": float(probs[i])} for i in order]
        demo = False
    else:
        mode, demo = "demo", True
        pre_ms = (time.perf_counter() - t0) * 1000
        t1 = time.perf_counter()
        pr = demo_analyse(img)
        inf_ms = (time.perf_counter() - t1) * 1000
        preds = [{"label": l, "name": "Healthy-looking leaf" if l.endswith("healthy") else "Possible infection",
                  "confidence": float(c)} for l, c in pr]
        warnings.append("DEMO MODE: no trained model found in /models, so this is only a rough colour check, "
                        "not a real diagnosis. Train + export the model (see README) for real results.")

    top = preds[0]
    advice = knowledge.advice_for(top["label"])
    if demo:
        advice["crop"] = "Unknown"
    if ratio < 0.12:
        warnings.append("This photo does not look much like a plant leaf. Take a close, well-lit photo of a single leaf.")
    if not demo and top["confidence"] < 0.60:
        warnings.append("The model is not very sure. Try another photo (close-up, good light, plain background).")

    total_ms = (time.perf_counter() - t_all) * 1000
    S.disease_latency.append(pre_ms + inf_ms)
    S.n_disease += 1

    result = {
        "mode": mode,
        "demo": demo,
        "predictions": preds,
        "advice": advice,
        "timing": {
            "preprocess_ms": round(pre_ms, 2),
            "inference_ms": round(inf_ms, 2),
            "pipeline_ms": round(pre_ms + inf_ms, 2),
            "total_ms": round(total_ms, 2),
            "fps": round(1000 / max(pre_ms + inf_ms, 0.01), 1),
        },
        "image": {"width": int(img.shape[1]), "height": int(img.shape[0]), "leaf_ratio": round(ratio, 3)},
        "warnings": warnings,
    }

    if compare and len(S.sessions) == 2 and not demo:
        tensor = preprocess(img)
        cmp = {}
        for k in ("fp32", "int8"):
            p, ms = run_onnx(k, tensor)
            i = int(np.argmax(p))
            cmp[k] = {"label": pretty(S.classes[i]), "confidence": float(p[i]), "inference_ms": round(ms, 2)}
        cmp["agree"] = cmp["fp32"]["label"] == cmp["int8"]["label"]
        cmp["speedup"] = round(cmp["fp32"]["inference_ms"] / max(cmp["int8"]["inference_ms"], 1e-6), 2)
        result["compare"] = cmp
    return result


# ----------------------------------------------------------------------------
# Yield endpoint
# ----------------------------------------------------------------------------
class YieldIn(BaseModel):
    crop: str
    N: float = Field(..., ge=0, le=500, description="Nitrogen kg/ha")
    P: float = Field(..., ge=0, le=300, description="Phosphorus kg/ha")
    K: float = Field(..., ge=0, le=400, description="Potassium kg/ha")
    pH: float = Field(..., ge=3, le=10)
    rainfall: float = Field(..., ge=0, le=5000, description="mm per season")
    temperature: float = Field(..., ge=0, le=50, description="average C")
    humidity: float = Field(60, ge=0, le=100)
    area_acres: float = Field(1, gt=0, le=10000)


def _predict_yield(crop_code: int, v: YieldIn, override: Optional[dict] = None) -> float:
    d = dict(N=v.N, P=v.P, K=v.K, pH=v.pH, rainfall=v.rainfall, temperature=v.temperature, humidity=v.humidity)
    if override:
        d.update(override)
    row = [[crop_code, d["N"], d["P"], d["K"], d["pH"], d["rainfall"], d["temperature"], d["humidity"]]]
    return float(max(S.booster.predict(np.array(row, dtype=np.float64))[0], 0.0))


def _factor_advice(v: YieldIn, ideal: dict):
    items = []

    def add(name, label, val, ideal_val, low, high, unit, low_msg, high_msg):
        ratio = val / ideal_val if ideal_val else 1
        if ratio < low:
            items.append({"factor": label, "status": "low", "value": val, "ideal": ideal_val, "unit": unit, "message": low_msg})
        elif ratio > high:
            items.append({"factor": label, "status": "high", "value": val, "ideal": ideal_val, "unit": unit, "message": high_msg})
        else:
            items.append({"factor": label, "status": "ok", "value": val, "ideal": ideal_val, "unit": unit, "message": "Within a good range."})

    add("N", "Nitrogen (N)", v.N, ideal["N"], 0.75, 1.3, "kg/ha",
        "Low nitrogen can cause pale leaves and slow growth. Consider urea / organic manure as per soil-test advice.",
        "Very high nitrogen wastes money and can make plants soft and disease-prone.")
    add("P", "Phosphorus (P)", v.P, ideal["P"], 0.75, 1.4, "kg/ha",
        "Low phosphorus weakens roots and flowering. Consider DAP / SSP as advised.",
        "Phosphorus is more than needed - you can reduce it.")
    add("K", "Potassium (K)", v.K, ideal["K"], 0.75, 1.4, "kg/ha",
        "Low potassium reduces grain/fruit quality and drought tolerance. Consider MOP.",
        "Potassium is more than needed - you can reduce it.")
    if v.pH < ideal["pH"] - 0.7:
        items.append({"factor": "Soil pH", "status": "low", "value": v.pH, "ideal": ideal["pH"], "unit": "",
                      "message": "Soil is too acidic for this crop. Liming can help (ask your KVK for the dose)."})
    elif v.pH > ideal["pH"] + 0.7:
        items.append({"factor": "Soil pH", "status": "high", "value": v.pH, "ideal": ideal["pH"], "unit": "",
                      "message": "Soil is too alkaline. Gypsum or organic matter can help (ask your KVK)."})
    else:
        items.append({"factor": "Soil pH", "status": "ok", "value": v.pH, "ideal": ideal["pH"], "unit": "", "message": "Within a good range."})
    add("rain", "Rainfall", v.rainfall, ideal["rainfall"], 0.7, 1.4, "mm",
        "Rainfall is low - plan irrigation (drip / mulching saves water).",
        "Heavy rainfall - make sure there is good drainage to avoid waterlogging.")
    if abs(v.temperature - ideal["temperature"]) > 5:
        st = "low" if v.temperature < ideal["temperature"] else "high"
        items.append({"factor": "Temperature", "status": st, "value": v.temperature, "ideal": ideal["temperature"], "unit": "C",
                      "message": "Temperature is outside the comfortable range - consider adjusting sowing date or variety."})
    else:
        items.append({"factor": "Temperature", "status": "ok", "value": v.temperature, "ideal": ideal["temperature"], "unit": "C",
                      "message": "Within a good range."})
    return items


@app.post("/api/yield")
def predict_yield(v: YieldIn):
    if S.booster is None:
        raise HTTPException(503, "Yield model not found. Run:  python tabular/train_lgbm.py")
    crops = S.yield_meta["crops"]
    if v.crop not in crops:
        raise HTTPException(400, f"Unknown crop '{v.crop}'. Choose one of: {', '.join(crops)}")
    t0 = time.perf_counter()
    info = crops[v.crop]
    code = info["code"]
    per_acre = _predict_yield(code, v)
    ms = (time.perf_counter() - t0) * 1000
    S.yield_latency.append(ms)
    S.n_yield += 1

    rel = info.get("rel_err", 0.12)
    ideal = info.get("ideal")
    out = {
        "crop": v.crop,
        "unit": S.yield_meta["unit"],
        "per_acre": round(per_acre, 2),
        "total": round(per_acre * v.area_acres, 2),
        "area_acres": v.area_acres,
        "range_per_acre": [round(per_acre * (1 - rel), 2), round(per_acre * (1 + rel), 2)],
        "typical_best": info.get("typical_yield"),
        "latency_ms": round(ms, 3),
        "synthetic_data": S.yield_meta.get("synthetic", False),
        "metrics": S.yield_meta.get("metrics", {}),
        "advice": [],
        "potential_per_acre": None,
    }
    if ideal:
        out["advice"] = _factor_advice(v, ideal)
        pot = _predict_yield(code, v, override=dict(N=ideal["N"], P=ideal["P"], K=ideal["K"], pH=ideal["pH"]))
        out["potential_per_acre"] = round(max(pot, per_acre), 2)
    return out


@app.get("/api/crops")
def crops():
    if not S.yield_meta:
        return {"crops": {}}
    return {"crops": S.yield_meta["crops"], "unit": S.yield_meta["unit"]}


# ----------------------------------------------------------------------------
# Status / metrics / benchmark
# ----------------------------------------------------------------------------
def _size_mb(path: Path):
    return round(path.stat().st_size / 1e6, 2) if path.exists() else None


@app.get("/api/status")
def status():
    mode = "int8" if "int8" in S.sessions else ("fp32" if "fp32" in S.sessions else "demo")
    return {
        "vision_mode": mode,
        "vision_models": {k: True for k in S.sessions},
        "classes": [pretty(c) for c in S.classes],
        "yield_ready": S.booster is not None,
        "yield_synthetic": S.yield_meta.get("synthetic") if S.yield_meta else None,
        "yield_metrics": S.yield_meta.get("metrics") if S.yield_meta else None,
        "model_sizes_mb": {
            "int8": _size_mb(MODELS / "leaf_int8.onnx"),
            "fp32": _size_mb(MODELS / "leaf_fp32.onnx"),
            "yield": _size_mb(MODELS / "yield_lgbm.txt"),
        },
        "system": {"python": platform.python_version(), "os": platform.system(), "cpu_count": psutil.cpu_count()},
        "offline": True,
    }


@app.get("/api/live-metrics")
def live_metrics():
    proc = psutil.Process()

    def avg(d):
        return round(sum(d) / len(d), 2) if d else None

    return {
        "ram_mb": round(proc.memory_info().rss / 1e6, 1),
        "cpu_percent": psutil.cpu_percent(interval=None),
        "uptime_s": int(time.time() - STARTED),
        "disease_requests": S.n_disease,
        "yield_requests": S.n_yield,
        "disease_avg_ms": avg(S.disease_latency),
        "yield_avg_ms": avg(S.yield_latency),
    }


@app.get("/api/benchmark")
def benchmark_saved():
    p = MODELS / "benchmark_results.json"
    return json.loads(p.read_text()) if p.exists() else {"available": False}


@app.post("/api/benchmark/run")
def benchmark_run(runs: int = 50):
    if "fp32" not in S.sessions and "int8" not in S.sessions:
        raise HTTPException(400, "No vision model installed yet - nothing to benchmark. See README step 3-5.")
    script = ROOT / "benchmarks" / "benchmark.py"
    cmd = [sys.executable, str(script), "--runs", str(max(10, min(runs, 300))), "--models", str(MODELS)]
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=600)
    except subprocess.TimeoutExpired:
        raise HTTPException(504, "Benchmark took too long.")
    if r.returncode != 0:
        raise HTTPException(500, "Benchmark failed: " + (r.stderr or r.stdout)[-500:])
    return benchmark_saved()


@app.get("/api/health")
def health():
    return {"ok": True}


# ----------------------------------------------------------------------------
# Frontend (static website)
# ----------------------------------------------------------------------------
@app.exception_handler(HTTPException)
async def http_exc(_, exc: HTTPException):
    return JSONResponse({"error": exc.detail}, status_code=exc.status_code)


@app.get("/")
def index():
    return FileResponse(FRONTEND / "index.html")


app.mount("/", StaticFiles(directory=str(FRONTEND)), name="static")
