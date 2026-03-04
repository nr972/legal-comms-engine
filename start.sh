#!/usr/bin/env bash
set -e

echo "=== Legal Communications Engine ==="
echo ""

# Check for Python
if ! command -v python3 &> /dev/null; then
    echo "ERROR: Python 3 is required but not found."
    echo "Install Python 3.11+ from https://python.org"
    exit 1
fi

PYTHON_VERSION=$(python3 -c "import sys; print(f'{sys.version_info.major}.{sys.version_info.minor}')")
echo "Using Python $PYTHON_VERSION"

# Create virtual environment if it doesn't exist
if [ ! -d ".venv" ]; then
    echo "Creating virtual environment..."
    python3 -m venv .venv
fi

# Activate virtual environment
source .venv/bin/activate

# Install dependencies
echo "Installing dependencies..."
pip install -e . --quiet

# Create templates if they don't exist
if [ ! -f "templates/breach_cure_notice.docx" ]; then
    echo "Creating document templates..."
    python scripts/create_templates.py
fi

# Start API server in background
echo ""
echo "Starting API server on http://localhost:8000 ..."
uvicorn api.main:app --host 127.0.0.1 --port 8000 &
API_PID=$!

# Wait for API to be ready
echo "Waiting for API..."
for i in {1..30}; do
    if curl -s http://127.0.0.1:8000/health > /dev/null 2>&1; then
        echo "API is ready!"
        break
    fi
    sleep 1
done

# Start Streamlit frontend
echo "Starting frontend on http://localhost:8501 ..."
streamlit run lce_frontend/app.py --server.port 8501 --server.headless true &
STREAMLIT_PID=$!

echo ""
echo "==================================="
echo "  Legal Communications Engine"
echo "  Frontend: http://localhost:8501"
echo "  API Docs: http://localhost:8000/docs"
echo "==================================="
echo ""
echo "Press Ctrl+C to stop all services."

# Open browser
if command -v open &> /dev/null; then
    sleep 2
    open http://localhost:8501
elif command -v xdg-open &> /dev/null; then
    sleep 2
    xdg-open http://localhost:8501
fi

# Wait and cleanup on exit
cleanup() {
    echo ""
    echo "Shutting down..."
    kill $API_PID 2>/dev/null
    kill $STREAMLIT_PID 2>/dev/null
    wait $API_PID 2>/dev/null
    wait $STREAMLIT_PID 2>/dev/null
    echo "Done."
}
trap cleanup EXIT INT TERM

wait
