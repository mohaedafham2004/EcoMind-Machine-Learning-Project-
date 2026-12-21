FROM python:3.13-slim AS runtime
WORKDIR /app
COPY backend/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
FROM runtime
COPY backend backend
COPY simulation simulation
COPY machine_learning/common machine_learning/common
COPY artifacts/trained_models artifacts/trained_models
USER 10001
EXPOSE 8000
CMD ["python","-m","uvicorn","backend.app.main:app","--host","0.0.0.0"]
