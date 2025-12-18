FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY backend /app/backend
COPY frontend /app/frontend

ENV PYTHONPATH=/app

EXPOSE 7860

CMD ["gunicorn", "-b", "0.0.0.0:7860", "backend.app:app", "--timeout", "120"]
