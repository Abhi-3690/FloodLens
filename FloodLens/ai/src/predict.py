import argparse
import json
from pathlib import Path

import torch
from PIL import Image
from torch import nn
from torchvision import models, transforms

def main():
    p = argparse.ArgumentParser(description="Predict dry/flooded for one road image")
    p.add_argument("--image", type=Path, required=True)
    p.add_argument("--model-dir", type=Path, default=Path("ai/models"))
    a = p.parse_args()
    if not a.image.is_file():
        p.error(f"Image not found: {a.image}")

    meta = json.loads((a.model_dir / "model_metadata.json").read_text(encoding="utf-8"))
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model = models.mobilenet_v3_large(weights=None)
    model.classifier[-1] = nn.Linear(model.classifier[-1].in_features, len(meta["classes"]))
    state = torch.load(a.model_dir / "waterlogging_mobilenet_v3.pth",
                       map_location=device, weights_only=True)
    model.load_state_dict(state)
    model.to(device).eval()

    prep = transforms.Compose([
        transforms.Resize((meta["image_size"], meta["image_size"])),
        transforms.ToTensor(),
        transforms.Normalize(meta["mean"], meta["std"])
    ])
    with Image.open(a.image) as im:
        tensor = prep(im.convert("RGB")).unsqueeze(0).to(device)
    with torch.inference_mode():
        probs = torch.softmax(model(tensor), dim=1)[0]
    index = int(probs.argmax().item())
    print(json.dumps({
        "prediction": meta["classes"][index],
        "scores": {label: round(float(probs[i]), 4) for i, label in enumerate(meta["classes"])},
        "warning": "Raw model scores are not calibrated probabilities or a road-safety assessment."
    }, indent=2))

if __name__ == "__main__":
    main()
