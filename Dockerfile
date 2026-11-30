FROM node:22.16.0-alpine AS web
WORKDIR /build
COPY web/package*.json ./
RUN npm ci
COPY web/ ./
RUN npm run build

FROM python:3.13.3-slim AS engine
RUN apt-get update && apt-get install -y --no-install-recommends build-essential ca-certificates && rm -rf /var/lib/apt/lists/*
COPY scripts/install_stockfish.py /build/install_stockfish.py
RUN python /build/install_stockfish.py --destination /opt/stockfish-17.1

FROM python:3.13.3-slim AS runtime
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PYTHONPATH=/app/backend WEB_DIST=/app/web/dist STOCKFISH_HOME=/opt/stockfish-17.1
WORKDIR /app
COPY backend/requirements.txt /app/backend/requirements.txt
RUN pip install --no-cache-dir -r /app/backend/requirements.txt
COPY backend/ /app/backend/
COPY LICENSE THIRD_PARTY.md /app/
COPY --from=web /build/dist /app/web/dist
COPY --from=engine /opt/stockfish-17.1 /opt/stockfish-17.1
RUN useradd --create-home --uid 10001 chess
USER chess
EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000", "--no-proxy-headers"]
