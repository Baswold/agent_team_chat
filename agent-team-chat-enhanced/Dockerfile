# Multi-stage build for Agent Team Chat
FROM python:3.11-slim as builder

# Set working directory
WORKDIR /app

# Install build dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    g++ \
    make \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt pyproject.toml setup.py README.md ./
COPY src/ ./src/

# Install Python dependencies
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -e .

# Production stage
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Install runtime dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    sqlite3 \
    && rm -rf /var/lib/apt/lists/*

# Create non-root user
RUN useradd -m -u 1000 -s /bin/bash atc && \
    mkdir -p /app/data /app/images && \
    chown -R atc:atc /app

# Copy installed packages from builder
COPY --from=builder /usr/local/lib/python3.11/site-packages /usr/local/lib/python3.11/site-packages
COPY --from=builder /usr/local/bin /usr/local/bin

# Copy application code
COPY --chown=atc:atc src/ ./src/
COPY --chown=atc:atc frontend/ ./frontend/
COPY --chown=atc:atc examples/ ./examples/
COPY --chown=atc:atc pyproject.toml setup.py README.md ./
COPY --chown=atc:atc .env.example .env

# Switch to non-root user
USER atc

# Environment variables
ENV PYTHONUNBUFFERED=1 \
    ATC_DB_PATH=/app/data/data.db \
    ATC_IMAGE_DIR=/app/images \
    FLASK_HOST=0.0.0.0 \
    FLASK_PORT=5001 \
    FLASK_DEBUG=false \
    ATC_PRODUCTION=true

# Expose port
EXPOSE 5001

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:5001/api/health')" || exit 1

# Default command - run web UI
CMD ["python", "-m", "agent_team_chat.frontend"]
