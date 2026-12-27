"""
Quantize the FP32 ONNX model to INT8 with ONNX Runtime.

Static quantization (recommended) uses a few real leaf images to calibrate,
which keeps accuracy close to FP32. Dynamic quantization needs no images but
only quantizes weights (usually smaller speed-up for conv nets).

Run:
    python vision/quantize.py --calib data/plantvillage --n 100        # static (best)
    python vision/quantize.py --mode dynamic                           # no images needed

Output:
    models/leaf_int8.onnx
"""
import argparse
import random
from pathlib import Path

import cv2
import numpy as np
from onnxruntime.quantization import (CalibrationDataReader, QuantFormat,
                                      QuantType, quantize_dynamic, quantize_static)

ROOT = Path(__file__).resolve().parents[1]
MEAN = np.array([0.485, 0.456, 0.406], dtype=np.float32)
STD = np.array([0.229, 0.224, 0.225], dtype=np.float32)


def preprocess(path: str, mode: str = "imagenet") -> np.ndarray:
    """mode='imagenet' (MobileNet pipeline) or 'unit' (YOLOv8-cls: just /255)."""
    img = cv2.imread(path)
    img = cv2.cvtColor(cv2.resize(img, (224, 224)), cv2.COLOR_BGR2RGB).astype(np.float32) / 255.0
    if mode == "imagenet":
        img = (img - MEAN) / STD
    return img.transpose(2, 0, 1)[None]


class Reader(CalibrationDataReader):
    def __init__(self, files, input_name="input", mode="imagenet"):
        self.it = iter([{input_name: preprocess(str(f), mode)} for f in files])

    def get_next(self):
        return next(self.it, None)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mode", choices=["static", "dynamic"], default="static")
    ap.add_argument("--calib", default=str(ROOT / "data" / "plantvillage"))
    ap.add_argument("--n", type=int, default=100)
    ap.add_argument("--fp32", default=str(ROOT / "models" / "leaf_fp32.onnx"))
    ap.add_argument("--out", default=str(ROOT / "models" / "leaf_int8.onnx"))
    ap.add_argument("--preprocess", choices=["imagenet", "unit"], default="imagenet")
    args = ap.parse_args()

    if args.mode == "dynamic":
        quantize_dynamic(args.fp32, args.out, weight_type=QuantType.QUInt8)
    else:
        files = [p for p in Path(args.calib).rglob("*") if p.suffix.lower() in (".jpg", ".jpeg", ".png")]
        if not files:
            raise SystemExit(f"No calibration images found in {args.calib}")
        random.seed(0)
        files = random.sample(files, min(args.n, len(files)))
        print(f"Calibrating with {len(files)} images ...")
        import onnxruntime as ort
        input_name = ort.InferenceSession(args.fp32, providers=["CPUExecutionProvider"]).get_inputs()[0].name
        quantize_static(
            args.fp32, args.out, Reader(files, input_name, args.preprocess),
            quant_format=QuantFormat.QDQ,
            activation_type=QuantType.QUInt8, weight_type=QuantType.QInt8,
            per_channel=False,
        )

    a, b = Path(args.fp32).stat().st_size, Path(args.out).stat().st_size
    print(f"FP32: {a/1e6:.2f} MB  ->  INT8: {b/1e6:.2f} MB  ({a/b:.2f}x smaller)")


if __name__ == "__main__":
    main()
