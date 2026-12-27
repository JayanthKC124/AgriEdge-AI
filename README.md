# AgriEdge AI
**Edge-Based Offline Plant Disease & Yield Intelligence System Using Quantized Vision and Tabular Machine Learning**

VTU Belagavi - Dept. of AI & Data Science - 5th Sem Mini Project
Team: Aniket Joshi (2VX24AD017), Basavaraj Hukkeri (2VX24AD026), Jayant K.C (2VX24AD037), Harshavardan P (2VX24AD034)

A complete offline system: leaf-disease detection (quantized INT8 ONNX model) + crop-yield forecasting
(LightGBM) behind a FastAPI backend, with a user-friendly website (English + Kannada) that needs **no internet**.

---

## What is already done for you

| Part | Status |
|---|---|
| Website (Home, Leaf Doctor, Yield Forecast, Benchmarks, About, camera, Kannada) | Ready |
| FastAPI backend (disease, yield, live metrics, benchmark endpoints) | Ready |
| LightGBM yield model | **Trained and included** (on synthetic data - see note below) |
| Training / export / quantization / benchmark scripts | Ready |
| Leaf-disease model (MobileNetV3 INT8) | **You train it once** (Steps 2-5, about 30 minutes on free Colab) |

Until you add the trained vision model, the website runs in **Demo mode** (a rough colour check, clearly labelled).
As soon as `models/leaf_int8.onnx` exists, the site switches to the real model automatically.

---

## Step 1 - Run the website (2 minutes)

1. Install **Python 3.10 or newer** (tick "Add Python to PATH" on Windows).
2. Unzip this folder.
3. **Windows:** double-click `run.bat`  |  **Linux / Mac / Raspberry Pi:** `./run.sh`

The first run creates a virtual environment and installs packages (needs internet **once**). After that it is fully offline.
Your browser opens at **http://127.0.0.1:8000**.

Manual way:
```bash
python -m venv .venv
.venv\Scripts\activate          # Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
python run.py
```
Open on a phone (same Wi-Fi or phone hotspot): `python run.py --host 0.0.0.0`, then open the address it prints.
(On a phone use "Upload photo"; browsers only allow the live camera on localhost/HTTPS.)

---

## Step 2 - Get the dataset (PlantVillage)

1. Download **PlantVillage** from Kaggle (color images) and unzip it.
2. Pick a manageable subset (default: 6 tomato classes, 500 images each):
```bash
python vision/prepare_dataset.py --src "C:\path\to\plantvillage"
```
This creates `data/plantvillage/<class>/*.jpg`. Use `--classes` for other crops.

## Step 3 - Train the vision model (use Colab, it is free)

Open `vision/Colab_Train_AgriEdge.ipynb` in Google Colab (Runtime > T4 GPU) and run the cells top to bottom.
It trains MobileNetV3-Small (transfer learning), exports ONNX, quantizes to INT8 and gives you a `models_trained.zip`.

On your own PC instead (slower, needs `pip install -r requirements-train.txt`):
```bash
python vision/train_mobilenet.py --epochs 8
```

## Step 4 - Export to ONNX (FP32)
```bash
python vision/export_onnx.py          # -> models/leaf_fp32.onnx
```

## Step 5 - Quantize to INT8
```bash
python vision/quantize.py --calib data/plantvillage --n 100     # static INT8 (recommended)
python vision/quantize.py --mode dynamic                        # alternative, no images needed
```
Copy `models/leaf_fp32.onnx`, `models/leaf_int8.onnx` and `models/classes.json` into this project's `models/` folder
(if you trained on Colab, just unzip `models_trained.zip` there) and **restart** `python run.py`.
The pill at the top of the website should now say **INT8 model - offline**.

## Step 6 - Benchmark FP32 vs INT8 (your report table)
```bash
python benchmarks/benchmark.py --runs 100 --val data/plantvillage --max-images 500
```
Or press **Run benchmark** on the website's Benchmarks tab. This writes `models/benchmark_results.json` and
`benchmarks/benchmark_table.md` (copy-paste into your report). **Run it on the device you demo on** (laptop / Raspberry Pi).

Want to check the INT8 + benchmark tooling *before* training? `python benchmarks/make_test_model.py` builds a tiny
random-weight model, quantizes it and lets you run the benchmark (predictions are meaningless - tooling test only).

---

## Using the website

* **Leaf Doctor** - upload / drag-drop / camera photo -> disease name, confidence ring, risk level, treatment and prevention advice,
  top-3 alternatives, preprocessing + inference time and FPS. Tick *Compare FP32 vs INT8* to run both models on the same photo.
* **Yield Forecast** - pick a crop, set N-P-K, pH, rainfall, temperature, humidity (or *Fill typical values*), get yield per acre,
  likely range, what you could reach with ideal nutrients, and plain-language tips per factor.
* **Benchmarks** - live RAM/CPU/latency tiles + saved FP32 vs INT8 table with bars.
* **EN / ಕನ್ನಡ** switch in the top-right. (Ask a Kannada speaker to proofread the translations in `frontend/app.js`.)

## API (for your report)

| Method | URL | Purpose |
|---|---|---|
| POST | `/api/disease` | form-data `file`, `model` (auto/int8/fp32), `compare` |
| POST | `/api/yield` | JSON: crop, N, P, K, pH, rainfall, temperature, humidity, area_acres |
| GET | `/api/status` `/api/crops` `/api/live-metrics` `/api/benchmark` | info |
| POST | `/api/benchmark/run` | run the FP32 vs INT8 benchmark |

(The built-in Swagger `/docs` page is switched off on purpose - it loads files from a CDN and would break the offline promise.)

## Test that it is truly offline
Turn off Wi-Fi / unplug the cable, restart `python run.py`, and use every tab. Nothing loads from the internet:
no CDN, no web fonts, no external API. (Say this in the viva - and demonstrate it.)

## Project structure
```
AgriEdge-AI/
  run.py  run.bat  run.sh        start everything
  backend/main.py                FastAPI app + inference + serves the website
  backend/knowledge.py           offline disease advice
  frontend/                      index.html, style.css, app.js, assets/bg.svg
  vision/                        prepare_dataset, train_mobilenet, export_onnx, quantize,
                                 train_yolov8_cls (optional), Colab notebook
  tabular/                       make_dataset, train_lgbm
  benchmarks/                    benchmark.py, make_test_model.py
  models/                        yield_lgbm.txt + yield_meta.json (included); add leaf_*.onnx + classes.json
  data/                          yield_data.csv (synthetic); data/plantvillage/ (you add)
  docs/VIVA_QA.md                questions & answers for the viva
```

## Mapping to the synopsis objectives

| Objective | Where |
|---|---|
| Offline vision model (YOLOv8-Nano / MobileNetV3) | `vision/train_mobilenet.py` (MobileNetV3-Small), `vision/train_yolov8_cls.py` (YOLOv8n-cls) |
| INT8 ONNX quantization | `vision/quantize.py` (static QDQ + dynamic) |
| LightGBM yield regressor (N-P-K, pH, weather) | `tabular/train_lgbm.py` |
| FastAPI backend + web dashboard | `backend/main.py`, `frontend/` (HTML/CSS/JS instead of Streamlit, for a nicer offline UI) |
| FP32 vs INT8: latency, FPS, RAM, size | `benchmarks/benchmark.py`, Benchmarks tab |

## Be honest about these in your report / viva

* **Yield data is synthetic.** `tabular/make_dataset.py` simulates crop-response curves so the project runs offline out of the box.
  The R² (about 0.985) therefore measures how well LightGBM learns *that simulation*, **not** real-farm accuracy.
  The website says so on the Yield tab. For better marks, replace `data/yield_data.csv` with a real dataset
  (same columns) and run `python tabular/train_lgbm.py --real`.
* **"At least 3x" smaller/faster is a target, not a guarantee.** INT8 usually gives about 3.5-4x smaller files; speed-up depends on the CPU
  (CPUs with VNNI/AVX512 or ARM dot-product help most). Report what *you* measure.
* PlantVillage photos have plain backgrounds; accuracy on real field photos is lower. Mention this as future work (collect local field images).
* Disease advice is general guidance - always confirm chemical use with the local KVK.

## Troubleshooting

| Problem | Fix |
|---|---|
| `python` not found | Reinstall Python and tick *Add to PATH*; try `py run.py` on Windows |
| Site says Demo mode | `models/leaf_int8.onnx` (or `leaf_fp32.onnx`) **and** `models/classes.json` must exist; restart `run.py` |
| Camera button does nothing | Allow camera permission; use `http://127.0.0.1:8000` (not a LAN IP); or use *Upload photo* |
| Port already in use | `python run.py --port 9000` |
| `onnxruntime` install fails on Raspberry Pi | Use 64-bit Raspberry Pi OS and Python 3.9-3.11, `pip install onnxruntime` |
| Quantized model much less accurate | Use `--n 200` calibration images from all classes; compare with `--mode dynamic` |

## Suggested team split
1. Vision training + dataset (Colab) 2. Quantization + benchmarking 3. LightGBM + real yield data 4. Backend + website + report/PPT.
