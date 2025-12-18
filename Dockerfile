FROM python:3.11-slim

# -------------------------
# System setup
# -------------------------
ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# -------------------------
# Install Python dependencies
# -------------------------
COPY requirements.txt /app/requirements.txt
RUN pip install --no-cache-dir -r requirements.txt

# -------------------------
# Copy application code
# -------------------------
COPY backend /app/backend
COPY frontend /app/frontend

# -------------------------
# Expose HF Spaces port
# -------------------------
EXPOSE 7860

# -------------------------
# IMPORTANT:
# Run gunicorn FROM backend directory
# so `from model import ...` always works
# -------------------------
WORKDIR /app/backend
CMD ["gunicorn", "-b", "0.0.0.0:7860", "app:app", "--timeout", "120"]
