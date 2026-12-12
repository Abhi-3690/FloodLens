import io
import json
from functools import lru_cache
from pathlib import Path

import torch
from PIL import Image, UnidentifiedImageError
from torch import nn
from torchvision import models, transforms


BASE_DIR = Path(__file__).resolve().parents[2]
MODEL_DIR = BASE_DIR / "ai" / "models"


@lru_cache(maxsize=1)
def load_model():
    metadata = json.loads(
        (MODEL_DIR / "model_metadata.json").read_text(encoding="utf-8")
    )

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

    model = models.mobilenet_v3_large(weights=None)
    model.classifier[-1] = nn.Linear(
        model.classifier[-1].in_features,
        len(metadata["classes"])
    )

    state = torch.load(
        MODEL_DIR / "waterlogging_mobilenet_v3.pth",
        map_location=device,
        weights_only=True
    )

    model.load_state_dict(state)
    model.to(device).eval()

    preprocessing = transforms.Compose([
        transforms.Resize((metadata["image_size"], metadata["image_size"])),
        transforms.ToTensor(),
        transforms.Normalize(metadata["mean"], metadata["std"])
    ])

    return model, metadata, preprocessing, device


def predict_image(image_bytes: bytes):
    model, metadata, preprocessing, device = load_model()

    try:
        with Image.open(io.BytesIO(image_bytes)) as image:
            tensor = preprocessing(image.convert("RGB")).unsqueeze(0).to(device)
    except (UnidentifiedImageError, OSError, ValueError):
        raise ValueError("Invalid or unsupported image file.")

    with torch.inference_mode():
        scores = torch.softmax(model(tensor), dim=1)[0]

    index = int(scores.argmax().item())

    return {
        "prediction": metadata["classes"][index],
        "scores": {
            label: round(float(scores[i].item()), 4)
            for i, label in enumerate(metadata["classes"])
        },
        "warning": (
            "Experimental image classification only. Scores are not calibrated "
            "probabilities and do not establish road safety or passability."
        )
    }
