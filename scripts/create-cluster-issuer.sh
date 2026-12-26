#!/usr/bin/env bash
# Make this cluster's letsencrypt-prod ClusterIssuer (#2629 question 2). Both clusters sync the same Ingress
# manifests, which ask for letsencrypt-prod, but only AKS can pass Let's Encrypt's HTTP-01 check: Let's Encrypt
# can't reach the LAN. So the issuer isn't in git. On AKS this applies the ACME issuer; on k3s-lan it makes a local
# CA (signed by selfsigned-issuer, which stays in git) and a CA issuer under the same name. Needs the kubectl context
# of the cluster, and refuses to run when the context's nodes don't match the cluster argument. Safe to re-run. Run it after letsencrypt-prod has left git, or Argo CD's self-heal puts the git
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

# 2026-12-24 (#2629): run as k3s-lan in an AKS context, this replaced AKS's ACME issuer. Check the cluster first.
aks_nodes="$(kubectl get nodes -l kubernetes.azure.com/cluster -o name)"
if [[ "$cluster" == aks && -z "$aks_nodes" ]]; then
  echo "the current kubectl context is not AKS; switch to fawkes-dev-aks and run again" >&2
  exit 1
fi
if [[ "$cluster" == k3s-lan && -n "$aks_nodes" ]]; then
  echo "the current kubectl context is AKS; switch to k3s-lan and run again" >&2
  exit 1
fi

# An issuer can't change type by apply: the old acme or ca fields would stay. Replace one of the other type.
if [[ "$cluster" == k3s-lan ]]; then
  live="$(kubectl get clusterissuer letsencrypt-prod -o jsonpath='{.spec.acme.server}' --ignore-not-found)"
else
  live="$(kubectl get clusterissuer letsencrypt-prod -o jsonpath='{.spec.ca.secretName}' --ignore-not-found)"
fi
if [[ -n "$live" ]]; then
  kubectl delete clusterissuer letsencrypt-prod
fi
manifests | kubectl apply -f -
if [[ "$cluster" == k3s-lan ]]; then
  kubectl wait --for=condition=Ready certificate/fawkes-local-ca -n cert-manager --timeout=120s
fi
kubectl get clusterissuer letsencrypt-prod
