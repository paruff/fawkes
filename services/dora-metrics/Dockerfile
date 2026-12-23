FROM python:3.13.18-alpine3.25

WORKDIR /app

# Alpine, because Debian's packages carry findings with no fixed version (#3124).
# upgrade: the publish scan fails on fixed CVEs the base image still carries.
RUN apk upgrade --no-cache

# gh CLI: the collector shells out to it rather than calling GitHub's REST/
# GraphQL API directly (see collectors/github.py's docstring for why).
# The official release, not Alpine's github-cli package: that one is older and has
# high findings, which Trivy can't see because it skips programs apk installed.
ARG GH_VERSION=2.108.0
RUN set -eu; \
    case "$(uname -m)" in \
      x86_64) arch=amd64 sha=09e70fd99387e52be0194131aafbac111d3404970ccc0a936f77654bba5f691e ;; \
      aarch64) arch=arm64 sha=46bb1b078dc84ce817b6a14dc1eeb3e1d7c7e6c16f61a84b73ed8a2f4466df02 ;; \
      *) echo "no gh checksum for $(uname -m)" >&2; exit 1 ;; \
    esac; \
    wget -qO /tmp/gh.tar.gz "https://github.com/cli/cli/releases/download/v${GH_VERSION}/gh_${GH_VERSION}_linux_${arch}.tar.gz"; \
    echo "$sha  /tmp/gh.tar.gz" | sha256sum -c -; \
    tar -xzf /tmp/gh.tar.gz -C /usr/local/bin --strip-components=2 "gh_${GH_VERSION}_linux_${arch}/bin/gh"; \
    rm /tmp/gh.tar.gz

COPY requirements.txt .
# pip goes after the install, as in smart-alerting: its bundled packages fail the scan.
RUN pip install --no-cache-dir --upgrade pip && \
    pip install --no-cache-dir -r requirements.txt && \
    rm -rf /usr/local/lib/python3.13/site-packages/pip* \
      /usr/local/lib/python3.13/site-packages/setuptools* \
      /usr/local/lib/python3.13/site-packages/pkg_resources

COPY app/ ./app/

RUN addgroup -g 1000 dora && adduser -D -u 1000 -G dora dora && chown -R dora:dora /app
USER dora

EXPOSE 8000

HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:8000/health')" || exit 1

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
