#!/usr/bin/env bash
# Release gate (#2724): cluster + Argo CD smoke tests on the LAN k3s. Called by `make test-live-lan` and by
# .github/workflows/release-gate-lan.yml (the NAS runner has no make). The nip.io ingress and per-component
# resource-limit tests are AKS-specific and stay in `make test-live`.
# A file joins once the nightly LAN smoke report (scripts/test-live-lan-report.sh) shows it clean on k3s-lan.
# Usage: LAN_CONTEXT=k3s-lan ./scripts/test-live-lan.sh
set -euo pipefail

ctx="${LAN_CONTEXT:-k3s-lan}"
kc="${TMPDIR:-/tmp}/fawkes-${ctx}.kubeconfig"
umask 077
kubectl config view --minify --flatten --context "$ctx" > "$kc"
REQUIRED_APPS_FILE="${REQUIRED_APPS_FILE:-scripts/lib/lan-required-apps.txt}" KUBECONFIG="$kc" pytest tests/smoke/test_smoke.py tests/smoke/test_argocd.py \
  tests/smoke/test_backstage.py tests/smoke/test_ingress.py tests/smoke/test_logging.py tests/smoke/test_postgres.py \
  -m smoke -v \
  -k "not nip_io and not requests_and_limits"
