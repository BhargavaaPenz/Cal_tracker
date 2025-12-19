import os
import io

import torch
import torch.nn as nn
from PIL import Image
from torchvision import transforms, models


# -------- Paths (works on Render) --------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
WEIGHTS_PATH = os.path.join(BASE_DIR, "model.pth")
CLASSES_PATH = os.path.join(BASE_DIR, "class_names.txt")

DEVICE = torch.device("cpu")  # Render free = CPU


def _load_class_names():
    with open(CLASSES_PATH, "r", encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]


def load_model():
    """
    Returns: (model, class_names)
    """
    class_names = _load_class_names()

    # ---- EfficientNet-B0 backbone (common) ----
    # If your weights were trained on effnet-b0, this matches most setups.
    model = models.efficientnet_b0(weights=None)

    # Replace classifier head to match Food-101
    in_features = model.classifier[1].in_features
    model.classifier[1] = nn.Linear(in_features, len(class_names))

    # Load weights
    state = torch.load(WEIGHTS_PATH, map_location=DEVICE)
    # state might be full dict or state_dict
    if isinstance(state, dict) and "state_dict" in state:
        state = state["state_dict"]
    model.load_state_dict(state, strict=True)

    model.to(DEVICE)
    model.eval()

    return model, class_names


# Preprocess must match training
_transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )
])


@torch.no_grad()
def predict_image(image_bytes, model, class_names):
    """
    image_bytes: raw bytes from uploaded file
    returns: (label, confidence_float_0_to_1)
    """
    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    x = _transform(img).unsqueeze(0).to(DEVICE)

    logits = model(x)
    probs = torch.softmax(logits, dim=1)[0]
    conf, idx = torch.max(probs, dim=0)

    label = class_names[int(idx.item())]
    return label, float(conf.item())
