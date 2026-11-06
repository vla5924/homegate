# syntax=docker/dockerfile:1

FROM node:24-alpine AS frontend-builder

WORKDIR /src/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci
COPY frontend/ ./
RUN npm run build

FROM python:3.12-slim AS runtime

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV HOMEGATE_DATA_DIR=/data
ENV HOMEGATE_FRONTEND_DIST=/app/frontend/dist

WORKDIR /app/backend
COPY backend/ ./
RUN python -m pip install --no-cache-dir .
RUN useradd --system --uid 1000 --user-group homegate
RUN mkdir -p /data
RUN chown -R homegate:homegate /data

COPY --from=frontend-builder --chown=homegate:homegate /src/frontend/dist /app/frontend/dist
USER homegate

EXPOSE 8000
CMD ["uvicorn", "homegate.app:app", "--host", "0.0.0.0", "--port", "8000"]
