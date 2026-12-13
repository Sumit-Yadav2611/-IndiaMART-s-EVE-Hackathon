#!/usr/bin/env bash
set -e

ROOT_DIR="$(cd "$(dirname "$0")" && pwd)"
echo "Starting ExportSaathi AI from $ROOT_DIR ..."

# 1. Setup Backend
cd "$ROOT_DIR/backend"
if [ ! -d ".venv" ]; then
  echo "Creating Python virtual environment..."
  python3 -m venv .venv
fi
.venv/bin/pip install -q -r requirements.txt

# 2. Setup Frontend
cd "$ROOT_DIR/frontend"
if [ ! -d "node_modules" ]; then
  echo "Installing frontend npm dependencies..."
  npm install
fi

# 3. Start Backend & Frontend
cd "$ROOT_DIR/backend"
echo "Starting FastAPI backend on http://localhost:8000 (API docs: http://localhost:8000/docs)"
.venv/bin/uvicorn app.main:app --host 127.0.0.1 --port 8000 &
BACKEND_PID=$!

cd "$ROOT_DIR/frontend"
echo "Starting Next.js frontend on http://localhost:3000"
npm run dev &
FRONTEND_PID=$!

trap "echo 'Stopping ExportSaathi AI...'; kill $BACKEND_PID $FRONTEND_PID 2>/dev/null || true" EXIT INT TERM
wait
