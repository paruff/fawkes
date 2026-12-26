# The golden-path verifier account

`fawkes/golden-path-verifier` is the read-only account the nightly checks log in as. On `fawkes-dev-aks` it is the
account of the `GOLDEN_PATH_KUBECONFIG` secret, used by the golden-path verification, `Detect Bootstrap Drift`, the
AKS smoke tests and the AKS member journeys. Nothing in this directory is synced by Argo CD; the owner applies it by
hand after review.

| File | What it gives the account |
|------|---------------------------|
| `serviceaccount.yaml` | The account itself and the Secret that holds its token |
| `read-rbac.yaml` | `get` and `list` on what the checks read |
| `portforward-rbac.yaml` | `kubectl port-forward` in monitoring, logging and fawkes, and the Backstage plane token |
| `admission-probe-rbac.yaml` | `create` on pods in staging, for the admission dry run (a real write: see its header) |
| `dex-test-users-rbac.yaml` | `get` on the one Secret `argocd/argocd-dex-test-users` |

On `fawkes-dev-aks` the account was created by hand, and Git has no record of how. `serviceaccount.yaml` is its first
version in Git, written for k3s-lan (owner decision, 2026-12-26, #3416 question 1, option 1).

**Name the cluster on every command.** Each command below passes `--context`. Never rely on the current context: on
24 Dec a script ran against the wrong cluster because it did.

## Create the account on k3s-lan

Check the context and the namespaces the files bind in. The account should not exist yet (`NotFound`).

```bash
kubectl --context k3s-lan get namespace fawkes argocd monitoring logging staging ingress-nginx
kubectl --context k3s-lan -n fawkes get serviceaccount golden-path-verifier
```

A missing namespace makes the objects in it fail to apply; the rest still apply. See what would change, then apply:

```bash
kubectl --context k3s-lan diff -f docs/runbooks/golden-path-verifier/serviceaccount.yaml \
  -f docs/runbooks/golden-path-verifier/read-rbac.yaml -f docs/runbooks/golden-path-verifier/portforward-rbac.yaml \
  -f docs/runbooks/golden-path-verifier/admission-probe-rbac.yaml \
  -f docs/runbooks/golden-path-verifier/dex-test-users-rbac.yaml
kubectl --context k3s-lan apply -f docs/runbooks/golden-path-verifier/serviceaccount.yaml
kubectl --context k3s-lan apply -f docs/runbooks/golden-path-verifier/read-rbac.yaml
kubectl --context k3s-lan apply -f docs/runbooks/golden-path-verifier/portforward-rbac.yaml
kubectl --context k3s-lan apply -f docs/runbooks/golden-path-verifier/admission-probe-rbac.yaml
kubectl --context k3s-lan apply -f docs/runbooks/golden-path-verifier/dex-test-users-rbac.yaml
```

Check it. The first two answer `yes`, the last `no`; the token's length is printed, never the token:

```bash
kubectl --context k3s-lan auth can-i get secret/argocd-dex-test-users -n argocd --as=system:serviceaccount:fawkes:golden-path-verifier
kubectl --context k3s-lan auth can-i list applications.argoproj.io -A --as=system:serviceaccount:fawkes:golden-path-verifier
kubectl --context k3s-lan auth can-i list secrets -n argocd --as=system:serviceaccount:fawkes:golden-path-verifier
kubectl --context k3s-lan -n fawkes get secret golden-path-verifier-token -o jsonpath='{.data.token}' | wc -c
```

## Make its kubeconfig without printing the token

The file is written to a private temporary directory, with one context named `k3s-lan` (the name the LAN workflows
use). The server address is the one your `k3s-lan` context uses: it must be one the NAS runner reaches, as in the
`LAN_K3S_KUBECONFIG` secret. Do not run these with `set -x`.

```bash
umask 077
DIR="$(mktemp -d)"
OUT="$DIR/verifier-k3s-lan.kubeconfig"
SERVER="$(kubectl --context k3s-lan config view --minify -o jsonpath='{.clusters[0].cluster.server}')"
kubectl --context k3s-lan config view --raw --minify --flatten \
  -o jsonpath='{.clusters[0].cluster.certificate-authority-data}' | base64 -d > "$DIR/ca.crt"
TOKEN="$(kubectl --context k3s-lan -n fawkes get secret golden-path-verifier-token -o jsonpath='{.data.token}' | base64 -d)"
kubectl --kubeconfig "$OUT" --context k3s-lan config set-cluster k3s-lan --server="$SERVER" \
  --certificate-authority="$DIR/ca.crt" --embed-certs=true
kubectl --kubeconfig "$OUT" --context k3s-lan config set-credentials golden-path-verifier --token="$TOKEN"
unset TOKEN
kubectl --kubeconfig "$OUT" --context k3s-lan config set-context k3s-lan --cluster=k3s-lan \
  --user=golden-path-verifier --namespace=fawkes
kubectl --kubeconfig "$OUT" --context k3s-lan config use-context k3s-lan
```

Check that it logs in as the verifier and can do no more (`yes`, then `no`):

```bash
kubectl --kubeconfig "$OUT" --context k3s-lan auth whoami
kubectl --kubeconfig "$OUT" --context k3s-lan auth can-i get secret/argocd-dex-test-users -n argocd
kubectl --kubeconfig "$OUT" --context k3s-lan auth can-i create deployments -n fawkes
```

Store it as a repository secret, read from a pipe so it is never shown, then delete the local copy. Use a new
secret: `LAN_K3S_KUBECONFIG` is the release gate's and the LAN smoke report's, and `GOLDEN_PATH_KUBECONFIG` is AKS.

```bash
base64 < "$OUT" | tr -d '\n' | gh secret set LAN_GOLDEN_PATH_KUBECONFIG --repo uFawkes/fawkes
rm -rf "$DIR"
```

## Revoke

Deleting the token Secret ends every kubeconfig made from it; `kubectl delete -f` on a file removes what it grants.

```bash
kubectl --context k3s-lan -n fawkes delete secret golden-path-verifier-token
```

## On fawkes-dev-aks

The account already exists there. Do not apply `serviceaccount.yaml` without looking first: the diff shows whether the
account's token came from a Secret of this name.

```bash
kubectl --context fawkes-dev-aks diff -f docs/runbooks/golden-path-verifier/serviceaccount.yaml
```
