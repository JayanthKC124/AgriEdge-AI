# Viva preparation - AgriEdge AI

## 30-second summary
"Our system runs completely offline on a laptop or Raspberry Pi. A MobileNetV3 model, quantized from FP32 to INT8 and run with ONNX Runtime,
diagnoses leaf diseases from a photo. A LightGBM model forecasts crop yield from soil N-P-K, pH and weather. A FastAPI backend serves both models
and a local website, and a benchmark page compares FP32 and INT8 for size, latency, FPS and RAM."

## Data flow
`Leaf image -> OpenCV (resize 224x224, BGR->RGB, /255, mean/std normalise) -> INT8 ONNX Runtime -> softmax -> class + confidence -> advice`
`Soil/weather form -> LightGBM -> yield per acre (+ likely range, nutrient advice)`

## Likely questions

**1. Why offline / edge AI?**
Farms often have no or unstable internet. Cloud APIs add latency, cost and privacy concerns. On-device inference gives instant results with no data leaving the device.

**2. Why MobileNetV3-Small?**
It is designed for mobile CPUs: depthwise-separable convolutions, about 2.5 M parameters, small file, fast on CPU. Transfer learning from ImageNet gives high accuracy with few images and short training.

**3. What is quantization? What did you do?**
Storing weights/activations as 8-bit integers instead of 32-bit floats. Model file becomes about 4x smaller, integer math is faster on CPUs, and memory bandwidth drops. We used ONNX Runtime *static* quantization (QDQ format): about 100 real leaf images calibrate the activation ranges, so accuracy stays close to FP32.

**4. Static vs dynamic quantization?**
Dynamic: weights are INT8, activations quantized at run time - no calibration data, but less speed-up for conv nets. Static: both quantized using calibration data - faster and usually the better choice for CNNs.

**5. Did accuracy drop?**
Report your measured FP32 vs INT8 accuracy from `benchmarks/benchmark.py --val ...` (target: within 2 percentage points).

**6. Why ONNX Runtime?**
One portable format, optimised CPU kernels (including INT8), runs on Windows, Linux and ARM (Raspberry Pi) without PyTorch installed.

**7. Why LightGBM for yield?**
Tabular data with mixed scales and non-linear interactions; gradient-boosted trees are strong, fast to train, tiny at inference, and give feature importance. Metrics: RMSE, MAE, R², and per-crop relative error (used for the "likely range").

**8. Is your yield data real?**
No - it is generated from agronomic response curves so the pipeline works offline out of the box; the website says so. R² on this data shows the pipeline works, not real-world accuracy. Next step: train on real field/government data (same columns) with `--real`.

**9. How do you measure latency, FPS and RAM?**
Warm up 10 runs, then time N single-image runs with `time.perf_counter()` (average and p95). FPS = 1000 / average ms. RAM = increase in process RSS after loading the model, measured in a fresh subprocess with `psutil`.

**10. Limitations?**
PlantVillage has plain backgrounds; real field photos are harder. Only a few crops/diseases. Yield model depends on data quality. Advice is general, not a replacement for an agriculture officer.

**11. Future work**
Collect local field images, add more crops, TFLite for Android, on-device mobile app, soil-sensor input, more languages, federated updates when internet is available.

**12. How does the website know a photo is not a leaf?**
Cheap OpenCV check: fraction of green/yellow/brown (HSV) pixels. If it is very low, the UI warns the user. It also warns when model confidence is below 60%.

## Demo script (3 minutes)
1. Turn Wi-Fi off. Open the site - point out *INT8 model - offline* pill.
2. Leaf Doctor: upload a diseased tomato leaf -> show confidence, advice, timings. Tick *Compare FP32 vs INT8* and show the speed-up on the same photo.
3. Yield Forecast: pick Rice, lower nitrogen, predict -> show advice and "possible with ideal nutrients".
4. Benchmarks tab: show the table and bars. Switch to ಕನ್ನಡ to show accessibility.
