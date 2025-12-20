import io
import os

import torch
import torch.nn.functional as F
from PIL import Image
from torchvision import transforms, models

# -------------------------------------------------
# Render-safe absolute paths (THIS is the key fix)
# -------------------------------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH = os.path.join(BASE_DIR, "model.pth")
CLASS_NAMES_PATH = os.path.join(BASE_DIR, "class_names.txt")


def load_class_names():
    with open(CLASS_NAMES_PATH, "r", encoding="utf-8") as f:
        return [line.strip() for line in f if line.strip()]


def create_model(num_classes: int):
    model = models.efficientnet_b0(weights=None)
    in_features = model.classifier[1].in_features
    model.classifier[1] = torch.nn.Linear(in_features, num_classes)
    return model


# ✅ keep exactly like your old file
transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
])


def load_model():
    class_names = load_class_names()
    num_classes = len(class_names)

    model = create_model(num_classes)

    # Load weights
    state = torch.load(MODEL_PATH, map_location="cpu")

    # Support checkpoints saved as {"state_dict": ...}
    if isinstance(state, dict) and "state_dict" in state:
        state = state["state_dict"]

    model.load_state_dict(state, strict=True)
    model.eval()
    return model, class_names


def preprocess_image(image_bytes):
    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    return transform(img).unsqueeze(0)


def predict_image(image_bytes, model, class_names):
    tensor = preprocess_image(image_bytes)
    with torch.no_grad():
        output = model(tensor)
        probs = F.softmax(output, dim=1)
        prob, idx = torch.max(probs, 1)
    return class_names[idx.item()], float(prob.item())
