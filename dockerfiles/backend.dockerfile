FROM python:3.13-slim

# system dependency for pytesseract: the OCR binary + Swedish language data
RUN apt-get update \
 && apt-get install -y --no-install-recommends tesseract-ocr tesseract-ocr-swe \
 && rm -rf /var/lib/apt/lists/*

WORKDIR /app
RUN pip install --no-cache-dir uv

# dependency layer: root manifest, lockfile, and every workspace member's manifest
COPY pyproject.toml uv.lock ./
COPY backend/pyproject.toml backend/pyproject.toml
#COPY frontend/pyproject.toml frontend/pyproject.toml
RUN uv sync --frozen --no-dev --no-install-workspace --package backend

# code + knowledge_base (the LanceDB folder lives in backend/src)
COPY backend/src backend/src

ENV PATH="/app/.venv/bin:$PATH"
ENV PYTHONPATH=/app/backend/src
WORKDIR /app/backend/src

EXPOSE 8000
CMD ["uvicorn", "backend.api:app", "--host", "0.0.0.0", "--port", "8000"]