# Self-hosted GitHub Actions runner for the Synology NAS (x86_64), ADR-041.
# Adds the tools the golden-path-verification planes call. Versions are pinned and the
# downloaded binaries are checked against the publishers' checksums.
FROM ghcr.io/actions/actions-runner:2.338.2

USER root
ARG KUBECTL_VERSION=v1.37.1
ARG COSIGN_VERSION=v3.1.6

RUN apt-get update \
 && apt-get install -y --no-install-recommends ca-certificates curl gh jq make python3-pytest python3-yaml \
 && rm -rf /var/lib/apt/lists/*

RUN set -eux; \
    curl -fsSLo /usr/local/bin/kubectl "https://dl.k8s.io/release/${KUBECTL_VERSION}/bin/linux/amd64/kubectl"; \
    echo "$(curl -fsSL "https://dl.k8s.io/release/${KUBECTL_VERSION}/bin/linux/amd64/kubectl.sha256")  /usr/local/bin/kubectl" | sha256sum -c -; \
    chmod 0755 /usr/local/bin/kubectl; \
    base="https://github.com/sigstore/cosign/releases/download/${COSIGN_VERSION}"; \
    curl -fsSLo /tmp/cosign-linux-amd64 "${base}/cosign-linux-amd64"; \
    curl -fsSL "${base}/cosign_checksums.txt" | grep ' cosign-linux-amd64$' > /tmp/cosign.sha; \
    (cd /tmp && sha256sum -c cosign.sha); \
    install -m 0755 /tmp/cosign-linux-amd64 /usr/local/bin/cosign; \
    rm -f /tmp/cosign-linux-amd64 /tmp/cosign.sha

COPY --chmod=0755 entrypoint.sh /entrypoint.sh
USER runner
ENTRYPOINT ["/entrypoint.sh"]
