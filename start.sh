#!/usr/bin/env bash
# PlantCare AI — Launcher script for Backend and Frontend
set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

BACKEND_PORT="${BACKEND_PORT:-8000}"
FRONTEND_PORT="${FRONTEND_PORT:-8080}"

echo "Starting PlantCare AI..."

# Free up ports if in use (when fuser is available)
if command -v fuser >/dev/null 2>&1; then
    fuser -k "${BACKEND_PORT}/tcp" 2>/dev/null || true
    fuser -k "${FRONTEND_PORT}/tcp" 2>/dev/null || true
fi

# 1. Start Backend
echo "Starting Backend on http://localhost:${BACKEND_PORT}..."
cd "$SCRIPT_DIR/backend"
if [ -d "venv" ]; then
    # shellcheck disable=SC1091
    source venv/bin/activate
elif ! python3 -c "import fastapi, uvicorn" >/dev/null 2>&1; then
    echo "Virtual environment not found! Creating..."
    python3 -m venv venv
    # shellcheck disable=SC1091
    source venv/bin/activate
    pip install -r requirements.txt
fi

UVICORN_ARGS=(app.main:app --host 0.0.0.0 --port "$BACKEND_PORT")
if [ ! -f "/.dockerenv" ] && [ "${UVICORN_RELOAD:-1}" = "1" ]; then
    UVICORN_ARGS+=(--reload)
fi

uvicorn "${UVICORN_ARGS[@]}" &
BACKEND_PID=$!

# 2. Start Frontend (with /api and /uploads proxy for custom port mappings)
echo "Starting Frontend on http://localhost:${FRONTEND_PORT}..."
cd "$SCRIPT_DIR/frontend"
python3 serve.py "$FRONTEND_PORT" "$BACKEND_PORT" &
FRONTEND_PID=$!

echo ""
echo "=========================================================="
echo "  🌱 PlantCare AI is running!"
echo "  🌐 Frontend:  http://localhost:${FRONTEND_PORT}"
echo "  ⚡ Backend:   http://localhost:${BACKEND_PORT}"
echo "  📖 API Docs:  http://localhost:${BACKEND_PORT}/docs"
echo "=========================================================="
echo "Press [Ctrl+C] to stop all servers."
echo ""

# Handle shutdown gracefully
cleanup() {
    trap - SIGINT SIGTERM EXIT
    echo ""
    echo "Stopping PlantCare AI servers..."
    [ -n "${BACKEND_PID:-}" ] && kill "$BACKEND_PID" 2>/dev/null || true
    [ -n "${FRONTEND_PID:-}" ] && kill "$FRONTEND_PID" 2>/dev/null || true
    wait 2>/dev/null || true
    exit 0
}

trap cleanup SIGINT SIGTERM EXIT
wait -n "$BACKEND_PID" "$FRONTEND_PID" 2>/dev/null || wait
