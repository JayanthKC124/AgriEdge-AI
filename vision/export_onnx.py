"""
Export the trained PyTorch model to ONNX (FP32).

Run:
    python vision/export_onnx.py
Output:
    models/leaf_fp32.onnx
"""
import json
from pathlib import Path

import torch
import torch.nn as nn
from torchvision import models

ROOT = Path(__file__).resolve().parents[1]


def main():
    classes = json.loads((ROOT / "models" / "classes.json").read_text())
    model = models.mobilenet_v3_small(weights=None)
    model.classifier[3] = nn.Linear(model.classifier[3].in_features, len(classes))
    model.load_state_dict(torch.load(ROOT / "models" / "leaf_mobilenetv3.pt", map_location="cpu"))
    model.eval()

    dummy = torch.randn(1, 3, 224, 224)
    out = ROOT / "models" / "leaf_fp32.onnx"
    kwargs = dict(
        input_names=["input"], output_names=["logits"],
        dynamic_axes={"input": {0: "batch"}, "logits": {0: "batch"}},
        opset_version=17,
    )
    try:   # new PyTorch (>=2.5) defaults to the dynamo exporter; the classic exporter is the safest here
        torch.onnx.export(model, dummy, str(out), dynamo=False, **kwargs)
    except TypeError:   # older PyTorch has no `dynamo` argument
        torch.onnx.export(model, dummy, str(out), **kwargs)
    print(f"Exported {out}  ({out.stat().st_size/1e6:.2f} MB)")


if __name__ == "__main__":
    main()
