# Self-hosted GitHub Actions runner for the Synology NAS (x86_64), ADR-041.
# Adds the tools the golden-path-verification planes call. Versions are pinned and the
# downloaded binaries are checked against the publishers' checksums.
FROM ghcr.io/actions/actions-runner:2.338.2

USER root
ARG KUBECTL_VERSION=v1.37.1
ARG COSIGN_VERSION=v3.1.6
ARG AZURE_CLI_VERSION=2.94.1-1~noble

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

# Azure CLI: the AKS Argo CD plan and apply run on this runner (#2190). Installed from Microsoft's
# apt repository; the signing key's fingerprint is checked before apt trusts it.
RUN set -eux; \
    apt-get update; \
    apt-get install -y --no-install-recommends gnupg; \
    install -d -m 0755 /etc/apt/keyrings; \
    curl -fsSL https://packages.microsoft.com/keys/microsoft.asc | gpg --dearmor -o /etc/apt/keyrings/microsoft.gpg; \
    gpg --show-keys --with-colons /etc/apt/keyrings/microsoft.gpg | grep -q 'BC528686B50D79E339D3721CEB3E94ADBE1229CF'; \
    echo "deb [arch=amd64 signed-by=/etc/apt/keyrings/microsoft.gpg] https://packages.microsoft.com/repos/azure-cli/ noble main" > /etc/apt/sources.list.d/azure-cli.list; \
    apt-get update; \
    apt-get install -y --no-install-recommends "azure-cli=${AZURE_CLI_VERSION}"; \
    rm -rf /var/lib/apt/lists/*

COPY --chmod=0755 entrypoint.sh /entrypoint.sh
USER runner
ENTRYPOINT ["/entrypoint.sh"]
