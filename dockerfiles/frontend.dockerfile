FROM python:3.13-slim

WORKDIR /app
RUN pip install --no-cache-dir uv

# every workspace member's manifest must be present for --frozen
COPY pyproject.toml uv.lock ./
COPY backend/pyproject.toml backend/pyproject.toml
COPY frontend/pyproject.toml frontend/pyproject.toml
RUN uv sync --frozen --no-dev --no-install-workspace --package frontend

COPY frontend/src frontend/src

ENV PATH="/app/.venv/bin:$PATH"
ENV PYTHONPATH=/app/frontend/src
WORKDIR /app/frontend/src

EXPOSE 8501
CMD ["streamlit", "run", "frontend/app.py", "--server.address=0.0.0.0", "--server.port=8501"]