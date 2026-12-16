FROM python:3.13.15-slim

WORKDIR /app

# Take OS fixes at build time (#3054): the base image lags the Debian security archive.
RUN apt-get update && apt-get upgrade -y \
    && rm -rf /var/lib/apt/lists/*

# Install dependencies
COPY requirements.txt .
# pip vendors its own copies of certifi, urllib3, msgpack and setuptools, which Trivy reports even though the
# app never loads them. Nothing needs pip at runtime, so remove it once the dependencies are installed.
RUN pip install --no-cache-dir -r requirements.txt \
    && pip uninstall -y pip

# Copy application code
COPY app/ ./app/

# Create non-root user
RUN useradd -m -u 1000 space && \
    chown -R space:space /app

USER space

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD python -c "import httpx; httpx.get('http://localhost:8000/health')" || exit 1

# Run application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
