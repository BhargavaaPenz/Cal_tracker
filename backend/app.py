from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

# Because gunicorn runs from /app/backend
# these imports will ALWAYS resolve correctly
from model import load_model, predict_image
from food_macros import FOOD_MACROS

import os

# -------------------------
# Paths
# -------------------------
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FRONTEND_DIR = os.path.join(BASE_DIR, "..", "frontend")

# -------------------------
# App setup
# -------------------------
app = Flask(__name__)
CORS(app)

# -------------------------
# Load model ONCE at startup
# -------------------------
print("🔄 Loading EfficientNet model...")
model, class_names = load_model()
print("✅ Model loaded successfully")

# -------------------------
# Serve Frontend
# -------------------------
@app.route("/", methods=["GET"])
def serve_frontend():
    return send_from_directory(FRONTEND_DIR, "index.html")

@app.route("/<path:path>")
def serve_static(path):
    return send_from_directory(FRONTEND_DIR, path)

# -------------------------
# Health check
# -------------------------
@app.route("/ping", methods=["GET"])
def ping():
    return "ok", 200

# -------------------------
# Prediction API
# -------------------------
@app.route("/predict", methods=["POST"])
def predict():
    try:
        if "image" not in request.files:
            return jsonify({"error": "No image uploaded"}), 400

        image_bytes = request.files["image"].read()

        food_label, confidence = predict_image(
            image_bytes=image_bytes,
            model=model,
            class_names=class_names
        )

        macros = FOOD_MACROS.get(
            food_label,
            {
                "calories": 0,
                "protein": 0,
                "carbs": 0,
                "fat": 0,
                "fiber": 0,
                "sugar": 0
            }
        )

        return jsonify({
            "food": food_label,
            "confidence": round(float(confidence), 4),
            "calories": macros["calories"],
            "protein": macros["protein"],
            "carbs": macros["carbs"],
            "fat": macros["fat"],
            "fiber": macros["fiber"],
            "sugar": macros["sugar"]
        })

    except Exception as e:
        print("❌ Prediction error:", e)
        return jsonify({"error": str(e)}), 500
