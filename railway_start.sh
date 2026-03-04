#!/usr/bin/env bash
set -e

# Start API server in background
uvicorn api.main:app --host 0.0.0.0 --port 8000 &

# Wait for API to be ready
for i in {1..30}; do
    if curl -s http://127.0.0.1:8000/health > /dev/null 2>&1; then
        break
    fi
    sleep 1
done

# Start Streamlit frontend (foreground)
streamlit run lce_frontend/app.py \
    --server.port 8501 \
    --server.headless true \
    --server.address 0.0.0.0
