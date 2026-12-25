# Plan: each cluster's setup creates its own `letsencrypt-prod`

**Traces to:** fawkes#2629 question 2. On 2026-12-23 the owner picked option 1: take `letsencrypt-prod` out of the
git-synced apps, and have each cluster's setup create it.

## Why

`letsencrypt-prod` is defined in git twice, in `platform/networking/tls-cluster-issuer.yaml` (the `networking` app)
and in `platform/apps/cert-manager/cluster-issuer-letsencrypt-prod.yaml` (the `cluster-issuers` app, if it is
applied). The two copies differ in email and account-key Secret. Both clusters sync the same manifests, but
k3s-lan can't use ACME HTTP-01, because Let's Encrypt can't reach the LAN. It needs a local-CA issuer under the same
name, so the shared Ingress manifests keep working. A hand-made issuer would be put back to ACME by self-heal.

## Steps

1. **Hand-over guard (this PR).** Both git copies get `argocd.argoproj.io/sync-options: Prune=false`. Once that
   has synced, removing a copy from git leaves the live issuer in place instead of pruning it. A pruned issuer would
   stop renewals on AKS.
2. **Move (next PR, after step 1 has synced on both clusters).** Remove both copies from git. AKS's setup applies
   the ACME issuer, and the k3s-lan bootstrap creates a local CA and the CA issuer named `letsencrypt-prod`. Each
   step is idempotent, and the live object is replaced by `kubectl apply` from the setup.

## Verification Strategy

| Criterion                                         | Evidence                                                    | How                                                  |
| ------------------------------------------------- | ----------------------------------------------------------- | ---------------------------------------------------- |
| Both git copies are never pruned                  | Prune=false on both `letsencrypt-prod` ClusterIssuers       | `tests/unit/test_letsencrypt_prod_handover.py`       |
| The other issuers are untouched                   | `letsencrypt-staging` and `selfsigned-issuer` still in git   | the same test                                        |
| The guard is live before step 2                   | The annotation on the live issuer, on both clusters          | `kubectl get clusterissuer letsencrypt-prod -o yaml` |
| k3s-lan serves its Ingresses with the local CA    | Certificates Ready, issued by the local CA                   | step 2, `kubectl get certificate -A` on k3s-lan      |

## Progress

- 23 Dec 2026: step 1 merged (#3647).
- 24 Dec 2026: step 2, first part: `scripts/create-cluster-issuer.sh <aks|k3s-lan>` makes each cluster's
  `letsencrypt-prod`: the ACME issuer on AKS, and on k3s-lan a local CA (`fawkes-local-ca`, signed by
  `selfsigned-issuer`) with a CA issuer under the same name (`tests/unit/test_create_cluster_issuer.py`, against a
  fake kubectl). It changes nothing until someone runs it. The second part removes both git copies; the script runs
  on each cluster after that has synced, because self-heal would put the git copy back on k3s-lan. Not yet run on a
  cluster (unverified).
- 24 Dec 2026: step 2, second part: both git copies of `letsencrypt-prod` are removed (the `networking` app's
  `tls-cluster-issuer.yaml` entry and `platform/apps/cert-manager/cluster-issuer-letsencrypt-prod.yaml`).
  `tests/unit/test_letsencrypt_prod_handover.py` now checks that no git-synced manifest defines it. Prune=false from
  step 1 leaves the live issuer on each cluster; then the owner runs `scripts/create-cluster-issuer.sh` on AKS and on
  k3s-lan.
- 25 Dec 2026: on 24 Dec both runs of the script went to AKS, so AKS's `letsencrypt-prod` became the local CA
  issuer (found by the owner; repair steps on #2629). The script now refuses to run when the context's nodes don't
  match its argument (AKS nodes carry `kubernetes.azure.com/cluster`), and on AKS it replaces a CA issuer before it
  applies the ACME one. Three new cases in `tests/unit/test_create_cluster_issuer.py`, which fail on the old script.
  Not yet run on a cluster (unverified).
