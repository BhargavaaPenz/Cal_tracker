import io
import torch
import torch.nn.functional as F
from PIL import Image
from torchvision import transforms, models

MODEL_PATH = "model.pth"
CLASS_NAMES_PATH = "class_names.txt"

transform = transforms.Compose([
    transforms.Resize((224, 224)),
    transforms.ToTensor(),
    transforms.Normalize(mean=[0.485, 0.456, 0.406],
                         std=[0.229, 0.224, 0.225]),
])

def load_class_names():
    with open(CLASS_NAMES_PATH, "r") as f:
        return [line.strip() for line in f if line.strip()]

def create_model(num_classes: int):
    m = models.efficientnet_b0(weights=None)
    in_features = m.classifier[1].in_features
    m.classifier[1] = torch.nn.Linear(in_features, num_classes)
    return m

def load_model():
    class_names = load_class_names()
    model = create_model(len(class_names))

    ckpt = torch.load(MODEL_PATH, map_location="cpu")

    # supports both raw state_dict and wrapped checkpoints
    if isinstance(ckpt, dict) and "state_dict" in ckpt:
        ckpt = ckpt["state_dict"]

    # remove DataParallel prefix if present
    cleaned = {k.replace("module.", ""): v for k, v in ckpt.items()}

    model.load_state_dict(cleaned, strict=True)
    model.eval()
    return model, class_names

def predict_image(image_bytes: bytes, model, class_names):
    img = Image.open(io.BytesIO(image_bytes)).convert("RGB")
    x = transform(img).unsqueeze(0)

    with torch.no_grad():
        logits = model(x)
        probs = F.softmax(logits, dim=1)
        prob, idx = torch.max(probs, dim=1)

    return class_names[idx.item()], float(prob.item())
