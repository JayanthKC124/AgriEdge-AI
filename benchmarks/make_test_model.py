"""
Pipeline smoke test (NO training, NO dataset, NO PyTorch needed).

Builds a small RANDOM-WEIGHT conv-net in ONNX, quantizes it to INT8 and runs the
benchmark. Use it to check that onnxruntime + quantization + benchmarking work on
your laptop BEFORE you spend time training the real model.

The model is untrained, so its predictions are meaningless - never use it in the
dashboard. By default it writes to a scratch folder, not to models/.

Run:
    python benchmarks/make_test_model.py
    python benchmarks/benchmark.py --models benchmarks/_test_models --runs 50
"""
import json
import sys
from pathlib import Path

import numpy as np
import onnx
from onnx import TensorProto, helper, numpy_helper

HERE = Path(__file__).resolve().parent
OUT = HERE / "_test_models"
sys.path.insert(0, str(HERE.parent / "vision"))


def build(n_classes=4, seed=0):
    rng = np.random.default_rng(seed)
    inits, nodes = [], []

    def conv(name, x, cin, cout, stride):
        w = (rng.standard_normal((cout, cin, 3, 3)) * np.sqrt(2.0 / (cin * 9))).astype(np.float32)
        b = np.zeros(cout, np.float32)
        inits.extend([numpy_helper.from_array(w, name + "_w"), numpy_helper.from_array(b, name + "_b")])
        nodes.append(helper.make_node("Conv", [x, name + "_w", name + "_b"], [name + "_c"],
                                      kernel_shape=[3, 3], strides=[stride, stride], pads=[1, 1, 1, 1]))
        nodes.append(helper.make_node("Relu", [name + "_c"], [name + "_r"]))
        return name + "_r"

    x = "input"
    chans = [3, 32, 64, 128, 256]
    for i in range(4):
        x = conv(f"l{i}", x, chans[i], chans[i + 1], 2)
        x = conv(f"m{i}", x, chans[i + 1], chans[i + 1], 1)
    nodes.append(helper.make_node("GlobalAveragePool", [x], ["gap"]))
    nodes.append(helper.make_node("Flatten", ["gap"], ["flat"], axis=1))
    w = (rng.standard_normal((n_classes, 256)) * 0.05).astype(np.float32)
    inits.extend([numpy_helper.from_array(w, "fc_w"), numpy_helper.from_array(np.zeros(n_classes, np.float32), "fc_b")])
    nodes.append(helper.make_node("Gemm", ["flat", "fc_w", "fc_b"], ["logits"], transB=1))

    graph = helper.make_graph(
        nodes, "test_cnn",
        [helper.make_tensor_value_info("input", TensorProto.FLOAT, ["batch", 3, 224, 224])],
        [helper.make_tensor_value_info("logits", TensorProto.FLOAT, ["batch", n_classes])],
        initializer=inits,
    )
    model = helper.make_model(graph, opset_imports=[helper.make_opsetid("", 13)])
    model.ir_version = 8
    onnx.checker.check_model(model)
    return model


def main():
    OUT.mkdir(exist_ok=True)
    fp32 = OUT / "leaf_fp32.onnx"
    onnx.save(build(), str(fp32))
    (OUT / "classes.json").write_text(json.dumps(["Test___class_a", "Test___class_b", "Test___class_c", "Test___healthy"]))

    # make a few random "images" for static calibration
    import cv2
    calib = OUT / "calib"
    calib.mkdir(exist_ok=True)
    rng = np.random.default_rng(1)
    for i in range(20):
        cv2.imwrite(str(calib / f"{i}.jpg"), (rng.random((256, 256, 3)) * 255).astype(np.uint8))

    import quantize  # vision/quantize.py
    sys.argv = ["quantize", "--calib", str(calib), "--n", "20", "--fp32", str(fp32), "--out", str(OUT / "leaf_int8.onnx")]
    quantize.main()
    print("\nTest models written to", OUT)


if __name__ == "__main__":
    main()
