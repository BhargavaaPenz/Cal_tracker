import os
import io

import torch
import torch.nn as nn
from PIL import Image
from torchvision import transforms, models

# -------------------------
# Absolute paths (Render-safe)
# -------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "model.pth")
CLASS_NAMES_PATH = os.path.join(BASE_DIR, "class_names.txt")

DEVICE = torch.device("cpu")  # Render free tier = CPU


def load_class_names():
    if not os.path.exists(CLASS_NAMES_PATH):
        raise FileNotFoundError(f"class_names.txt not found at: {CLASS_NAMES_PATH}")

    with open(CLASS_NAMES_PATH, "r", encoding="utf-8") as f:
        names = [line.strip() for line in f if line.strip()]

    if not names:
        raise ValueError("class_names.txt is empty.")
    return names


def build_model(num_classes: int):
    """
    Build EfficientNet-B0 classifier for Food-101 (or your class count).
    If you trained a different EfficientNet variant, tell me and I’ll swap 1 line.
    """
    model = models.efficientnet_b0(weights=None)

    in_features = model.classifier[1].in_features
    model.classifier[1] = nn.Linear(in_features, num_classes)

    return model


def load_model():
    """
    Returns: (model, class_names)
    """
    class_names = load_class_names()

    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(f"model.pth not found at: {MODEL_PATH}")

    model = build_model(num_classes=len(class_names))

    state = torch.load(MODEL_PATH, map_location=DEVICE)

    # handle checkpoints that wrap state_dict
    if isinstance(state, dict) and "state_dict" in state:
        state = state["state_dict"]

    model.load_state_dict(state, strict=True)
    model.to(DEVICE)
    model.eval()

    return model, class_names


# Image preprocessing (ImageNet normalization is standard for EfficientNet)
_transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225]
    )
])


@torch.no_grad()
def predict_image(image_bytes: bytes, model, class_names):
    """
    Returns: (predicted_label, confidence_float_0_to_1)
    """
    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    x = _transform(img).unsqueeze(0).to(DEVICE)

    logits = model(x)
    probs = torch.softmax(logits, dim=1)[0]
    conf, idx = torch.max(probs, dim=0)

    label = class_names[int(idx.item())]
    return label, float(conf.item())
