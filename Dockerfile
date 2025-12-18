FROM python:3.11-slim

WORKDIR /app

# install deps
COPY backend/requirements.txt /app/backend/requirements.txt
RUN pip install --no-cache-dir -r /app/backend/requirements.txt

# copy code
COPY backend /app/backend
COPY frontend /app/frontend

EXPOSE 7860

# run the flask app via gunicorn, binding to HF required port
CMD ["gunicorn", "-b", "0.0.0.0:7860", "backend.app:app", "--timeout", "120"]
