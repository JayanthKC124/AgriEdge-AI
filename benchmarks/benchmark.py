"""
FP32 vs INT8 benchmark  (the table for your report / viva).

Measures, for each ONNX model in models/:
    * file size (MB)
    * average + p95 latency (ms) over N runs, single image, batch 1 (preprocessing excluded)
    * throughput (FPS) = 1000 / average latency
    * RAM: extra process memory after loading the model (measured in a fresh subprocess)
    * accuracy on a labelled folder (optional, --val data/plantvillage)

Run:
    python benchmarks/benchmark.py --runs 100
    python benchmarks/benchmark.py --runs 100 --val data/plantvillage --max-images 500

Output:
    models/benchmark_results.json   (the website's Benchmarks tab reads this)
    benchmarks/benchmark_table.md   (copy-paste into your report)
"""
import argparse
import json
import os
import statistics
import subprocess
import sys
import time
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)


def child_ram(model_path: str, name: str) -> float:
    """Load model in a clean subprocess and report RSS increase (MB)."""
    code = (
        "import psutil, numpy as np, onnxruntime as ort\n"
        "p = psutil.Process()\n"
        "base = p.memory_info().rss\n"
        f"s = ort.InferenceSession(r'{model_path}', providers=['CPUExecutionProvider'])\n"
        f"x = np.random.rand(1,3,224,224).astype(np.float32)\n"
        f"s.run(None, {{'{name}': x}})\n"
        "print((p.memory_info().rss - base)/1e6)\n"
    )
    out = subprocess.run([sys.executable, "-c", code], capture_output=True, text=True)
    try:
        return round(float(out.stdout.strip().splitlines()[-1]), 1)
    except Exception:
        return None


def prep(path, mode):
    import cv2
    img = cv2.imread(str(path))
    if img is None:
        return None
    img = cv2.cvtColor(cv2.resize(img, (224, 224)), cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
    if mode == "imagenet":
        img = (img - MEAN) / STD
    return img.transpose(2, 0, 1)[None]


def accuracy(sess, name, val_dir, classes, mode, max_images):
    exts = {".jpg", ".jpeg", ".png"}
    items = []
    for ci, c in enumerate(classes):
        d = Path(val_dir) / c
        if d.is_dir():
            items += [(p, ci) for p in sorted(d.iterdir()) if p.suffix.lower() in exts]
    if not items:
        return None
    rng = np.random.default_rng(0)
    rng.shuffle(items)
    items = items[:max_images]
    ok = n = 0
    for p, ci in items:
        x = prep(p, mode)
        if x is None:
            continue
        n += 1
        ok += int(np.argmax(sess.run(None, {name: x})[0][0]) == ci)
    return round(100 * ok / max(n, 1), 2)


def bench_one(path: Path, runs: int, mode, val, classes, max_images):
    import onnxruntime as ort
    so = ort.SessionOptions()
    so.log_severity_level = 3
    sess = ort.InferenceSession(str(path), so, providers=["CPUExecutionProvider"])
    name = sess.get_inputs()[0].name
    x = np.random.default_rng(0).random((1, 3, 224, 224), dtype=np.float32)
    for _ in range(10):  # warm-up
        sess.run(None, {name: x})
    times = []
    for _ in range(runs):
        t = time.perf_counter()
        sess.run(None, {name: x})
        times.append((time.perf_counter() - t) * 1000)
    avg = statistics.mean(times)
    res = {
        "file": path.name,
        "size_mb": round(path.stat().st_size / 1e6, 2),
        "avg_ms": round(avg, 2),
        "p95_ms": round(float(np.percentile(times, 95)), 2),
        "fps": round(1000 / avg, 1),
        "ram_mb": child_ram(str(path), name),
        "accuracy": accuracy(sess, name, val, classes, mode, max_images) if val else None,
    }
    return res


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=int, default=100)
    ap.add_argument("--models", default=str(ROOT / "models"))
    ap.add_argument("--val", default=None, help="folder with one sub-folder per class for accuracy")
    ap.add_argument("--max-images", type=int, default=500)
    args = ap.parse_args()

    mdir = Path(args.models)
    classes = json.loads((mdir / "classes.json").read_text()) if (mdir / "classes.json").exists() else []
    cfg = json.loads((mdir / "model_config.json").read_text()) if (mdir / "model_config.json").exists() else {}
    mode = cfg.get("preprocess", "imagenet")

    results = {}
    for key, fname in (("fp32", "leaf_fp32.onnx"), ("int8", "leaf_int8.onnx")):
        p = mdir / fname
        if p.exists():
            print(f"Benchmarking {fname} ...")
            results[key] = bench_one(p, args.runs, mode, args.val, classes, args.max_images)
            print("  ", results[key])

    if not results:
        raise SystemExit("No ONNX models found in " + str(mdir))

    out = {
        "available": True,
        "runs": args.runs,
        "machine": {
            "cpu_count": os.cpu_count(),
            "platform": sys.platform,
            "python": sys.version.split()[0],
        },
        "results": results,
    }
    if "fp32" in results and "int8" in results:
        a, b = results["fp32"], results["int8"]
        out["improvement"] = {
            "size_x": round(a["size_mb"] / b["size_mb"], 2),
            "latency_x": round(a["avg_ms"] / b["avg_ms"], 2),
            "fps_x": round(b["fps"] / a["fps"], 2),
            "ram_saved_mb": round(a["ram_mb"] - b["ram_mb"], 1) if a["ram_mb"] and b["ram_mb"] else None,
            "accuracy_drop": round(a["accuracy"] - b["accuracy"], 2) if a["accuracy"] is not None and b["accuracy"] is not None else None,
        }

    (mdir / "benchmark_results.json").write_text(json.dumps(out, indent=2))

    # markdown table for the report
    lines = ["| Metric | FP32 | INT8 |", "|---|---|---|"]
    r32, r8 = results.get("fp32", {}), results.get("int8", {})

    def cell(r, k, unit=""):
        v = r.get(k)
        return "-" if v is None else f"{v}{unit}"

    for label, k, unit in (("Model size", "size_mb", " MB"), ("Avg latency", "avg_ms", " ms"),
                           ("p95 latency", "p95_ms", " ms"), ("Throughput", "fps", " FPS"),
                           ("RAM after load", "ram_mb", " MB"), ("Accuracy", "accuracy", " %")):
        lines.append(f"| {label} | {cell(r32, k, unit)} | {cell(r8, k, unit)} |")
    table = "\n".join(lines)
    (ROOT / "benchmarks" / "benchmark_table.md").write_text(table + "\n")
    print("\n" + table)
    print(f"\nSaved {mdir/'benchmark_results.json'} and benchmarks/benchmark_table.md")


if __name__ == "__main__":
    main()
