import os
from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

from backend.model import load_model, predict_image
from backend.food_macros import FOOD_MACROS

# -------------------------
# Paths
# -------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.abspath(os.path.join(BASE_DIR, "..", "frontend"))

# -------------------------
# Create Flask app (Gunicorn needs this symbol at import time)
# -------------------------
app = Flask(__name__)
CORS(app)

# -------------------------
# Lazy-load model (so server boots even if model load is slow)
# -------------------------
_model = None
_class_names = None

def _ensure_model_loaded():
    global _model, _class_names
    if _model is None or _class_names is None:
        print("🔄 Loading model...")
        _model, _class_names = load_model()
        print("✅ Model loaded")


@app.get("/")
def serve_frontend():
    return send_from_directory(FRONTEND_DIR, "index.html")


@app.get("/<path:path>")
def serve_static(path):
    return send_from_directory(FRONTEND_DIR, path)


@app.get("/ping")
def ping():
    return "ok", 200


@app.post("/predict")
def predict():
    try:
        if "image" not in request.files:
            return jsonify({"error": "No image uploaded"}), 400

        _ensure_model_loaded()

        image_bytes = request.files["image"].read()

        food_label, confidence = predict_image(
            image_bytes=image_bytes,
            model=_model,
            class_names=_class_names
        )

        macros = FOOD_MACROS.get(food_label, {
            "calories": 0,
            "protein": 0,
            "carbs": 0,
            "fat": 0,
            "fiber": 0,
            "sugar": 0
        })

        return jsonify({
            "food": food_label,
            "confidence": round(float(confidence), 4),
            "calories": macros.get("calories", 0),
            "protein": macros.get("protein", 0),
            "carbs": macros.get("carbs", 0),
            "fat": macros.get("fat", 0),
            "fiber": macros.get("fiber", 0),
            "sugar": macros.get("sugar", 0),
        }), 200

    except Exception as e:
        print("❌ Prediction error:", repr(e))
        return jsonify({"error": str(e)}), 500
