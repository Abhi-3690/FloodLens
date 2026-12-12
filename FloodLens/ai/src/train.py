import argparse
import json
import random
import time
from pathlib import Path

import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader
from torchvision import datasets, models, transforms

CLASSES = ["dry", "flooded"]
SIZE = 224

def seed_all(seed):
    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)

def epoch_pass(model, loader, loss_fn, optimizer, device, training):
    model.train(training)
    loss_sum = correct = total = 0
    for x, y in loader:
        x, y = x.to(device), y.to(device)
        if training:
            optimizer.zero_grad(set_to_none=True)
        with torch.set_grad_enabled(training):
            logits = model(x)
            loss = loss_fn(logits, y)
            if training:
                loss.backward()
                optimizer.step()
        loss_sum += loss.item() * y.size(0)
        correct += (logits.argmax(1) == y).sum().item()
        total += y.size(0)
    return loss_sum / total, correct / total

def main():
    p = argparse.ArgumentParser(description="Train FloodLens binary waterlogging classifier")
    p.add_argument("--data-dir", type=Path, default=Path("ai/dataset"))
    p.add_argument("--output-dir", type=Path, default=Path("ai/models"))
    p.add_argument("--epochs", type=int, default=8)
    p.add_argument("--batch-size", type=int, default=8)
    p.add_argument("--learning-rate", type=float, default=1e-4)
    p.add_argument("--seed", type=int, default=42)
    a = p.parse_args()
    if a.epochs < 1 or a.batch_size < 1:
        p.error("--epochs and --batch-size must be positive")

    seed_all(a.seed)
    train_tf = transforms.Compose([
        transforms.Resize((SIZE, SIZE)),
        transforms.RandomHorizontalFlip(),
        transforms.RandomRotation(8),
        transforms.ColorJitter(brightness=.15, contrast=.15, saturation=.1),
        transforms.ToTensor(),
        transforms.Normalize([.485, .456, .406], [.229, .224, .225])
    ])
    val_tf = transforms.Compose([
        transforms.Resize((SIZE, SIZE)),
        transforms.ToTensor(),
        transforms.Normalize([.485, .456, .406], [.229, .224, .225])
    ])
    train_ds = datasets.ImageFolder(a.data_dir / "train", transform=train_tf)
    val_ds = datasets.ImageFolder(a.data_dir / "val", transform=val_tf)
    if train_ds.classes != CLASSES or val_ds.classes != CLASSES:
        p.error(f"Expected class folders {CLASSES}; got train={train_ds.classes}, val={val_ds.classes}")
    for name, ds in (("train", train_ds), ("val", val_ds)):
        counts = [ds.targets.count(i) for i in range(2)]
        if min(counts) < (2 if name == "train" else 1):
            p.error(f"{name} split needs both classes; current counts dry={counts[0]}, flooded={counts[1]}")

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    train_loader = DataLoader(train_ds, batch_size=a.batch_size, shuffle=True, num_workers=0)
    val_loader = DataLoader(val_ds, batch_size=a.batch_size, shuffle=False, num_workers=0)

    # ImageNet-pretrained MobileNetV3; train only the final classifier as a baseline.
    model = models.mobilenet_v3_large(weights=models.MobileNet_V3_Large_Weights.DEFAULT)
    in_features = model.classifier[-1].in_features
    model.classifier[-1] = nn.Linear(in_features, 2)
    for param in model.features.parameters():
        param.requires_grad = False
    model.to(device)

    loss_fn = nn.CrossEntropyLoss()
    optimizer = torch.optim.AdamW(
        (param for param in model.parameters() if param.requires_grad),
        lr=a.learning_rate
    )
    a.output_dir.mkdir(parents=True, exist_ok=True)
    best_acc, best_loss = -1.0, float("inf")
    started = time.time()
    print(f"Device: {device}; train={len(train_ds)}; val={len(val_ds)}")
    print(f"Class mapping: {train_ds.class_to_idx}")

    for ep in range(1, a.epochs + 1):
        tr_loss, tr_acc = epoch_pass(model, train_loader, loss_fn, optimizer, device, True)
        va_loss, va_acc = epoch_pass(model, val_loader, loss_fn, optimizer, device, False)
        print(f"Epoch {ep}/{a.epochs} | train loss={tr_loss:.4f} acc={tr_acc:.3f} "
              f"| val loss={va_loss:.4f} acc={va_acc:.3f}")
        if va_acc > best_acc or (va_acc == best_acc and va_loss < best_loss):
            best_acc, best_loss = va_acc, va_loss
            torch.save(model.state_dict(), a.output_dir / "waterlogging_mobilenet_v3.pth")

    metadata = {
        "architecture": "mobilenet_v3_large",
        "classes": CLASSES,
        "class_to_idx": train_ds.class_to_idx,
        "image_size": SIZE,
        "mean": [.485, .456, .406],
        "std": [.229, .224, .225],
        "best_validation_accuracy": best_acc,
        "best_validation_loss": best_loss,
        "train_images": len(train_ds),
        "validation_images": len(val_ds),
        "seed": a.seed,
        "device": str(device),
        "training_seconds": round(time.time() - started, 2),
        "warning": "Validation scores depend on dataset quality and independence; not calibrated safety probabilities."
    }
    (a.output_dir / "model_metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    print(f"Saved checkpoint: {a.output_dir / 'waterlogging_mobilenet_v3.pth'}")
    print(f"Best validation accuracy: {best_acc:.3f}")

if __name__ == "__main__":
    main()
