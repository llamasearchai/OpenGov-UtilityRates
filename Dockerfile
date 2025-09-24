# Multi-state OpenGov-Rates Docker Image
FROM python:3.11-slim

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    DEBIAN_FRONTEND=noninteractive

# Set work directory
WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    libffi-dev \
    libssl-dev \
    libxml2-dev \
    libxslt-dev \
    libjpeg-dev \
    libpng-dev \
    libfreetype6-dev \
    liblcms2-dev \
    libtiff5-dev \
    libwebp-dev \
    libharfbuzz-dev \
    libfribidi-dev \
    libxcb1-dev \
    libx11-dev \
    libxext-dev \
    libxrender-dev \
    libxrandr-dev \
    libxss-dev \
    libxtst-dev \
    libxv-dev \
    libxinerama-dev \
    libxdamage-dev \
    libdrm-dev \
    libxcomposite-dev \
    libxfixes-dev \
    libxkbcommon-dev \
    libgtk-3-dev \
    libgconf-2-4 \
    libnss3-dev \
    libgdk-pixbuf2.0-dev \
    libcairo-gobject2 \
    libpango-1.0-0 \
    libatk1.0-0 \
    libcairo-gobject2 \
    libgtk-3-0 \
    libgdk-pixbuf2.0-0 \
    && rm -rf /var/lib/apt/lists/*

# Create non-root user
RUN useradd --create-home --shell /bin/bash app \
    && chown -R app:app /app

# Switch to non-root user
USER app

# Copy requirements first for better Docker layer caching
COPY --chown=app:app requirements.txt ./
COPY --chown=app:app pyproject.toml ./

# Install Python dependencies
RUN pip install --user -r requirements.txt \
    && pip install --user -e .

# Copy source code
COPY --chown=app:app src/ ./src/
COPY --chown=app:app static/ ./static/

# Create data directory
RUN mkdir -p /app/data && chown app:app /app/data

# Set environment variables for runtime
ENV PATH="/home/app/.local/bin:${PATH}" \
    DATABASE_URL="sqlite:////app/data/opengovrates.db" \
    LOG_LEVEL="INFO"

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD python -c "import requests; requests.get('http://localhost:8000/health', timeout=5)" || exit 1

# Expose port
EXPOSE 8000

# Start application
CMD ["python", "-m", "uvicorn", "opengovrates.web.app:app", "--host", "0.0.0.0", "--port", "8000"]
