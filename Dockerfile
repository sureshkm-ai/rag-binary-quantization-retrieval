# Multi-stage Dockerfile for RAG Binary Quantization

# Stage 1: Base image with Python and Poetry
FROM python:3.11-slim as base

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    POETRY_VERSION=1.7.1 \
    POETRY_HOME="/opt/poetry" \
    POETRY_NO_INTERACTION=1 \
    POETRY_VIRTUALENVS_IN_PROJECT=true \
    POETRY_VIRTUALENVS_CREATE=true

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    build-essential \
    git \
    && rm -rf /var/lib/apt/lists/*

# Install Poetry
RUN curl -sSL https://install.python-poetry.org | python3 - \
    && ln -s /opt/poetry/bin/poetry /usr/local/bin/poetry

# Set working directory
WORKDIR /app


# Stage 2: Dependencies installation
FROM base as dependencies

# Copy dependency files
COPY pyproject.toml poetry.lock* ./

# Install dependencies (without dev dependencies for production)
RUN poetry install --only main --no-root --no-interaction --no-ansi


# Stage 3: Development image (with dev dependencies)
FROM dependencies as development

# Install dev dependencies
RUN poetry install --no-root --no-interaction --no-ansi

# Copy application code
COPY . .

# Install the application
RUN poetry install --no-interaction --no-ansi

# Expose port if needed (for future API)
EXPOSE 8000

# Default command
CMD ["poetry", "run", "rag-interactive"]


# Stage 4: Production image (optimized)
FROM base as production

# Copy virtual environment from dependencies stage
COPY --from=dependencies /app/.venv /app/.venv

# Copy application code
COPY . .

# Create necessary directories
RUN mkdir -p /app/data/embeddings /app/data/vector_stores /app/hf_cache /app/logs

# Set up Python path
ENV PATH="/app/.venv/bin:$PATH" \
    PYTHONPATH="/app/src:$PYTHONPATH"

# Create non-root user for security
RUN useradd -m -u 1000 raguser && \
    chown -R raguser:raguser /app

USER raguser

# Health check (optional, for future API)
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import sys; sys.exit(0)"

# Expose port
EXPOSE 8000

# Default command
CMD ["python", "-m", "scripts.interactive_query"]


# Stage 5: Builder stage (for building indexes)
FROM production as builder

# This stage is specifically for building indexes
# Can be run with: docker build --target builder

CMD ["python", "-m", "scripts.build_indexes"]
