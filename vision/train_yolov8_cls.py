"""
OPTIONAL alternative: YOLOv8-Nano *classification* (the synopsis mentions YOLOv8-Nano).

Ultralytics needs the dataset as  train/<class>/*.jpg  and  val/<class>/*.jpg.
This script builds that split from data/plantvillage, trains yolov8n-cls and
exports to ONNX. Note: the ONNX input/output names differ from the MobileNet
pipeline ("images"/"output0") and YOLO only scales pixels to 0-1 (no mean/std).
The backend auto-detects the input name and reads models/model_config.json
({"preprocess": "unit"}) which this script writes for you. When quantizing use
    python vision/quantize.py --preprocess unit

pip install ultralytics
python vision/train_yolov8_cls.py --epochs 10
"""
import argparse
import random
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def split(src: Path, dst: Path, ratio=0.8):
    random.seed(0)
    for cls in [d for d in src.iterdir() if d.is_dir()]:
        imgs = [p for p in cls.iterdir() if p.suffix.lower() in (".jpg", ".jpeg", ".png")]
        random.shuffle(imgs)
        k = int(len(imgs) * ratio)
        for name, group in (("train", imgs[:k]), ("val", imgs[k:])):
            out = dst / name / cls.name
            out.mkdir(parents=True, exist_ok=True)
            for p in group:
                shutil.copy2(p, out / p.name)


def main():
    from ultralytics import YOLO

    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=str(ROOT / "data" / "plantvillage"))
    ap.add_argument("--epochs", type=int, default=10)
    args = ap.parse_args()

    split_dir = ROOT / "data" / "yolo_split"
    if not split_dir.exists():
        split(Path(args.data), split_dir)

    model = YOLO("yolov8n-cls.pt")
    model.train(data=str(split_dir), epochs=args.epochs, imgsz=224, batch=32)
    path = model.export(format="onnx", imgsz=224, opset=13)
    import json
    names = model.names
    classes = [names[i] for i in sorted(names)]
    (ROOT / "models").mkdir(exist_ok=True)
    shutil.copy2(path, ROOT / "models" / "leaf_fp32.onnx")
    (ROOT / "models" / "classes.json").write_text(json.dumps(classes, indent=2))
    (ROOT / "models" / "model_config.json").write_text(json.dumps({"preprocess": "unit"}))
    print("Copied to models/leaf_fp32.onnx, classes.json, model_config.json")


if __name__ == "__main__":
    main()
