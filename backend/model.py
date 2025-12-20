import io
import os

import torch
import torch.nn.functional as F
from PIL import Image
from torchvision import transforms, models

# -------------------------
# Absolute paths (Render-safe)
# -------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "model.pth")          # your effnet weights (rename if needed)
CLASS_NAMES_PATH = os.path.join(BASE_DIR, "class_names.txt")

DEVICE = torch.device("cpu")


def load_class_names():
    if not os.path.exists(CLASS_NAMES_PATH):
        raise FileNotFoundError(f"Missing class_names.txt at: {CLASS_NAMES_PATH}")

    with open(CLASS_NAMES_PATH, "r", encoding="utf-8") as f:
        names = [line.strip() for line in f if line.strip()]

    if not names:
        raise ValueError("class_names.txt is empty.")
    return names


def create_model(num_classes: int):
    model = models.efficientnet_b0(weights=None)
    in_features = model.classifier[1].in_features
    model.classifier[1] = torch.nn.Linear(in_features, num_classes)
    return model


# ✅ EfficientNet expects ImageNet-style normalization in most transfer-learning setups
# ✅ Resize(256) + CenterCrop(224) is the standard eval pipeline
transform = transforms.Compose([
    transforms.Resize(256),
    transforms.CenterCrop(224),
    transforms.ToTensor(),
    transforms.Normalize(
        mean=[0.485, 0.456, 0.406],
        std=[0.229, 0.224, 0.225],
    ),
])


def load_model():
    class_names = load_class_names()
    num_classes = len(class_names)

    if not os.path.exists(MODEL_PATH):
        raise FileNotFoundError(f"Missing model weights at: {MODEL_PATH}")

    model = create_model(num_classes).to(DEVICE)

    ckpt = torch.load(MODEL_PATH, map_location=DEVICE)

    # handle checkpoints saved as {"state_dict": ...}
    if isinstance(ckpt, dict) and "state_dict" in ckpt:
        ckpt = ckpt["state_dict"]

    model.load_state_dict(ckpt, strict=True)
    model.eval()

    return model, class_names


def preprocess_image(image_bytes: bytes):
    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    x = transform(img).unsqueeze(0)
    return x.to(DEVICE)


def predict_image(image_bytes: bytes, model, class_names):
    tensor = preprocess_image(image_bytes)

    with torch.no_grad():
        output = model(tensor)
        probs = F.softmax(output, dim=1)
        prob, idx = torch.max(probs, 1)

    return class_names[idx.item()], float(prob.item())
