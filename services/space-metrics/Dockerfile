FROM python:3.13.18-alpine3.25

WORKDIR /app

# Alpine, because Debian's packages carry findings with no fixed version (#3054).
# Take OS fixes at build time: the base image lags the Alpine package index.
RUN apk upgrade --no-cache

# Install dependencies
COPY requirements.txt .
# pip vendors its own copies of certifi, urllib3, msgpack and setuptools, which Trivy reports even though the
# app never loads them. Nothing needs pip at runtime, so remove it once the dependencies are installed.
RUN pip install --no-cache-dir -r requirements.txt \
    && pip uninstall -y pip

# Copy application code
COPY app/ ./app/

# Create non-root user
RUN addgroup -g 1000 space && \
    adduser -D -u 1000 -G space space && \
    chown -R space:space /app

USER space

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD python -c "import httpx; httpx.get('http://localhost:8000/health')" || exit 1

# Run application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
