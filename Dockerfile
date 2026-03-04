FROM python:3.12-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy project files
COPY pyproject.toml .
COPY api/ api/
COPY lce_frontend/ lce_frontend/
COPY scripts/ scripts/
COPY templates/ templates/
COPY CLAUDE.md LICENSE README.md ./

# Install Python dependencies
RUN pip install --no-cache-dir .

# Create directories
RUN mkdir -p generated data/sample

# Create templates if not present
RUN python scripts/create_templates.py

EXPOSE 8000

CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
