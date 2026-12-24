#!/usr/bin/env bash
# Make this cluster's letsencrypt-prod ClusterIssuer (#2629 question 2). Both clusters sync the same Ingress
# manifests, which ask for letsencrypt-prod, but only AKS can pass Let's Encrypt's HTTP-01 check: Let's Encrypt
# can't reach the LAN. So the issuer isn't in git. On AKS this applies the ACME issuer; on k3s-lan it makes a local
# CA (signed by selfsigned-issuer, which stays in git) and a CA issuer under the same name. Needs the kubectl context
# of the cluster. Safe to re-run. Run it after letsencrypt-prod has left git, or Argo CD's self-heal puts the git
# copy back on k3s-lan.
#
# Usage: create-cluster-issuer.sh <aks|k3s-lan> [--print]
#   --print   only print the manifests; changes nothing
# Example: create-cluster-issuer.sh k3s-lan
set -euo pipefail

usage() {
  sed -n 's/^# \{0,1\}//p' "$0" | sed -n '/^Usage/,/^Example/p' >&2
  exit 2
}

[[ $# -eq 1 || ($# -eq 2 && "$2" == --print) ]] || usage
cluster="$1"
[[ "$cluster" == aks || "$cluster" == k3s-lan ]] || usage

acme_issuer() {
  cat << 'YAML'
apiVersion: cert-manager.io/v1
kind: ClusterIssuer
metadata:
  name: letsencrypt-prod
spec:
  acme:
    server: https://acme-v02.api.letsencrypt.org/directory
    email: admin@ufawkes.dev
    privateKeySecretRef:
      name: letsencrypt-prod-account-key
    solvers:
      - http01:
          ingress:
            ingressClassName: nginx
YAML
}

local_ca() {
  cat << 'YAML'
apiVersion: cert-manager.io/v1
kind: Certificate
metadata:
  name: fawkes-local-ca
  namespace: cert-manager
spec:
  isCA: true
  commonName: Fawkes k3s-lan CA
  secretName: fawkes-local-ca
  duration: 87600h
  privateKey:
    algorithm: ECDSA
    size: 256
  issuerRef:
    name: selfsigned-issuer
    kind: ClusterIssuer
---
apiVersion: cert-manager.io/v1
kind: ClusterIssuer
metadata:
  name: letsencrypt-prod
spec:
  ca:
    secretName: fawkes-local-ca
YAML
}

manifests() { if [[ "$cluster" == aks ]]; then acme_issuer; else local_ca; fi; }

if [[ $# -eq 2 ]]; then
  manifests
  exit 0
fi

if [[ "$cluster" == k3s-lan ]]; then
  # An ACME issuer can't become a CA issuer by apply: the old acme fields would stay. Replace it.
  live="$(kubectl get clusterissuer letsencrypt-prod -o jsonpath='{.spec.acme.server}' --ignore-not-found)"
  if [[ -n "$live" ]]; then
    kubectl delete clusterissuer letsencrypt-prod
  fi
fi
manifests | kubectl apply -f -
if [[ "$cluster" == k3s-lan ]]; then
  kubectl wait --for=condition=Ready certificate/fawkes-local-ca -n cert-manager --timeout=120s
fi
kubectl get clusterissuer letsencrypt-prod
