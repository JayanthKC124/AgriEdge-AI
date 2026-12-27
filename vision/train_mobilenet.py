"""
Fine-tune MobileNetV3-Small for leaf-disease classification (PyTorch).

DATASET LAYOUT (PlantVillage from Kaggle, 'color' folder):
    data/plantvillage/
        Tomato___Early_blight/ *.jpg
        Tomato___Late_blight/  *.jpg
        Tomato___healthy/      *.jpg
        ...
Put only the classes you want (5-10 classes keeps training fast on Colab/CPU).
The script splits 80/20 into train/val automatically.

Run (Colab GPU recommended):
    python vision/train_mobilenet.py --data data/plantvillage --epochs 8

Outputs (models/):
    leaf_mobilenetv3.pt   PyTorch weights
    classes.json          class names (order matters)
    train_report.json     accuracy per epoch
"""
import argparse
import json
import time
from pathlib import Path

import torch
import torch.nn as nn
from torch.utils.data import DataLoader, random_split
from torchvision import datasets, models, transforms

ROOT = Path(__file__).resolve().parents[1]
MEAN, STD = [0.485, 0.456, 0.406], [0.229, 0.224, 0.225]  # must match backend preprocessing


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--data", default=str(ROOT / "data" / "plantvillage"))
    ap.add_argument("--epochs", type=int, default=8)
    ap.add_argument("--batch", type=int, default=32)
    ap.add_argument("--lr", type=float, default=1e-3)
    ap.add_argument("--workers", type=int, default=2)
    args = ap.parse_args()

    device = "cuda" if torch.cuda.is_available() else "cpu"
    print("Device:", device)

    train_tf = transforms.Compose([
        transforms.RandomResizedCrop(224, scale=(0.7, 1.0)),
        transforms.RandomHorizontalFlip(),
        transforms.RandomRotation(15),
        transforms.ColorJitter(0.2, 0.2, 0.2),
        transforms.ToTensor(),
        transforms.Normalize(MEAN, STD),
    ])
    val_tf = transforms.Compose([
        transforms.Resize((224, 224)),
        transforms.ToTensor(),
        transforms.Normalize(MEAN, STD),
    ])

    full_train = datasets.ImageFolder(args.data, transform=train_tf)
    full_val = datasets.ImageFolder(args.data, transform=val_tf)
    classes = full_train.classes
    n = len(full_train)
    n_val = int(0.2 * n)
    g = torch.Generator().manual_seed(42)
    idx_train, idx_val = random_split(range(n), [n - n_val, n_val], generator=g)
    train_ds = torch.utils.data.Subset(full_train, idx_train.indices)
    val_ds = torch.utils.data.Subset(full_val, idx_val.indices)
    print(f"{len(classes)} classes, {len(train_ds)} train / {len(val_ds)} val images")

    train_dl = DataLoader(train_ds, batch_size=args.batch, shuffle=True, num_workers=args.workers)
    val_dl = DataLoader(val_ds, batch_size=args.batch, shuffle=False, num_workers=args.workers)

    model = models.mobilenet_v3_small(weights=models.MobileNet_V3_Small_Weights.IMAGENET1K_V1)
    model.classifier[3] = nn.Linear(model.classifier[3].in_features, len(classes))
    model.to(device)

    opt = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=1e-4)
    sched = torch.optim.lr_scheduler.CosineAnnealingLR(opt, T_max=args.epochs)
    loss_fn = nn.CrossEntropyLoss(label_smoothing=0.05)

    history, best = [], 0.0
    out = ROOT / "models"
    out.mkdir(exist_ok=True)

    for ep in range(1, args.epochs + 1):
        t0 = time.time()
        model.train()
        tr_loss = 0.0
        for x, y in train_dl:
            x, y = x.to(device), y.to(device)
            opt.zero_grad()
            loss = loss_fn(model(x), y)
            loss.backward()
            opt.step()
            tr_loss += loss.item() * x.size(0)
        sched.step()

        model.eval()
        correct = 0
        with torch.no_grad():
            for x, y in val_dl:
                x, y = x.to(device), y.to(device)
                correct += (model(x).argmax(1) == y).sum().item()
        acc = correct / len(val_ds)
        history.append({"epoch": ep, "train_loss": tr_loss / len(train_ds), "val_acc": acc})
        print(f"epoch {ep}/{args.epochs}  loss={tr_loss/len(train_ds):.4f}  val_acc={acc:.4f}  ({time.time()-t0:.0f}s)")
        if acc >= best:
            best = acc
            torch.save(model.state_dict(), out / "leaf_mobilenetv3.pt")

    (out / "classes.json").write_text(json.dumps(classes, indent=2))
    (out / "train_report.json").write_text(json.dumps({"best_val_acc": best, "history": history}, indent=2))
    print(f"Best val accuracy: {best:.4f}. Saved models/leaf_mobilenetv3.pt + classes.json")


if __name__ == "__main__":
    main()
