#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
export PYTHONPATH="$PWD/backend"
export PUBLIC_ORIGIN="${PUBLIC_ORIGIN:-http://127.0.0.1:5173}"
export COOKIE_SECURE="${COOKIE_SECURE:-false}"
.venv/bin/alembic -c backend/alembic.ini upgrade head
.venv/bin/python -m app.openings
.venv/bin/python -m app.analysis --enqueue-existing
api_pid=''; worker_pid=''; analysis_pid=''; knowledge_pid=''; web_pid=''
cleanup() {
  for pid in "$api_pid" "$worker_pid" "$analysis_pid" "$knowledge_pid" "$web_pid"; do
    if [ -n "$pid" ]; then kill "$pid" 2>/dev/null || true; fi
  done
}
trap cleanup EXIT INT TERM
.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000 & api_pid=$!
.venv/bin/python -m app.worker & worker_pid=$!
.venv/bin/python -m app.analysis_worker & analysis_pid=$!
.venv/bin/python -m app.knowledge_worker & knowledge_pid=$!
npm --prefix web run dev -- --port 5173 --strictPort & web_pid=$!
wait "$api_pid" "$worker_pid" "$analysis_pid" "$knowledge_pid" "$web_pid"
