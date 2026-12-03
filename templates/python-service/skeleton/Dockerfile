# Multi-stage Docker build for ${{ values.name }} service
# =============================================================================

# --- Build stage ---
FROM python:3.13.15-slim AS builder

WORKDIR /build

COPY requirements.txt .
RUN pip install --no-cache-dir --prefix=/install -r requirements.txt

# --- Runtime stage ---
FROM python:3.13.15-slim AS runtime

# Security: upgrade packages, create non-root user
RUN apt-get update && apt-get upgrade -y && rm -rf /var/lib/apt/lists/*

RUN groupadd -r appuser && useradd -r -g appuser -d /app -s /sbin/nologin appuser

WORKDIR /app

COPY --from=builder /install /usr/local
COPY app/ ./app/

# The app never invokes pip at runtime (dependencies are already installed
# above) - remove pip/setuptools/pkg_resources rather than patch them.
# pip vendors its own copies of setuptools and msgpack internally
# (pip/_vendor/), so upgrading pip doesn't fully clear their CVEs; the base
# image's own bundled pip/setuptools carry known vulnerabilities
# (CVE-2026-13346, CVE-2025-47273, CVE-2026-59890, GHSA-6v7p-g79w-8964)
# that are moot once the tooling that ships them is gone.
RUN rm -rf /usr/local/lib/python3.13/site-packages/pip* \
  /usr/local/lib/python3.13/site-packages/setuptools* \
  /usr/local/lib/python3.13/site-packages/pkg_resources

RUN chown -R appuser:appuser /app

USER appuser

# Links the ghcr package to this repo, so it is public with it (the pipeline scans and staging pulls it).
LABEL org.opencontainers.image.source="https://github.com/${{ (values.repoUrl | parseRepoUrl).owner }}/${{ (values.repoUrl | parseRepoUrl).repo }}"

EXPOSE ${{ values.port }}

HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:${{ values.port }}/health')" || exit 1

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "${{ values.port }}"]
