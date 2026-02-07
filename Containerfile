# =============================================================================
# Dossier - Multi-stage Container Build
# =============================================================================
# Build: docker build -f Containerfile -t dossier:latest .
# Run:   docker run --rm -v "$PWD:/work" -w /work dossier:latest build --config dossier.yml
# =============================================================================

# -----------------------------------------------------------------------------
# Stage 1: Builder - Install dependencies with uv
# -----------------------------------------------------------------------------
FROM python:3.14-slim AS builder

# Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /usr/local/bin/uv

# Set environment variables
ENV UV_COMPILE_BYTECODE=1 \
    UV_LINK_MODE=copy \
    UV_PYTHON_DOWNLOADS=never

WORKDIR /app

# Install dependencies first (better layer caching)
COPY pyproject.toml uv.lock ./
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-install-project --no-dev

# Copy source code and install project
COPY src/ ./src/
COPY README.md ./
RUN --mount=type=cache,target=/root/.cache/uv \
    uv sync --frozen --no-dev

# -----------------------------------------------------------------------------
# Stage 2: Runtime - Minimal production image
# -----------------------------------------------------------------------------
FROM python:3.14-slim AS runtime

# Labels for container registry
LABEL org.opencontainers.image.title="Dossier" \
      org.opencontainers.image.description="Build rental application PDF dossiers" \
      org.opencontainers.image.source="https://github.com/nahuel11500/dossier" \
      org.opencontainers.image.licenses="MIT"

# Create non-root user for security
RUN groupadd --gid 1000 appgroup && \
    useradd --uid 1000 --gid appgroup --shell /bin/bash --create-home appuser

# Set environment variables
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONFAULTHANDLER=1 \
    PATH="/app/.venv/bin:$PATH"

WORKDIR /app

# Copy virtual environment from builder
COPY --from=builder --chown=appuser:appgroup /app/.venv /app/.venv

# Copy application source
COPY --from=builder --chown=appuser:appgroup /app/src /app/src

# Switch to non-root user
USER appuser

# Default command: run dossier CLI
ENTRYPOINT ["dossier"]
