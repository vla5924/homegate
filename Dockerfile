FROM node:24-alpine@sha256:d8d97e479cdc64f052f81f129362168717c59783ade8dcc1abd22e1cca8dbd7c AS frontend-builder

WORKDIR /src/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM python:3.12-slim@sha256:4a68d3169325c47e1bafbb86425220f03fbdff6f079a419e8d39407183288217 AS runtime

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV HOMEGATE_DATA_DIR=/data
ENV HOMEGATE_FRONTEND_DIST=/app/frontend/dist

WORKDIR /app/backend
COPY backend/homegate ./homegate
COPY backend/requirements.lock ./requirements.lock
RUN python -m pip install --no-cache-dir --require-hashes -r requirements.lock
RUN useradd --system --uid 1000 --user-group homegate
RUN mkdir -p /data
RUN chown -R homegate:homegate /data

COPY --from=frontend-builder --chown=homegate:homegate /src/frontend/dist /app/frontend/dist
USER homegate

EXPOSE 8000
CMD ["uvicorn", "homegate.app:app", "--host", "0.0.0.0", "--port", "8000"]
