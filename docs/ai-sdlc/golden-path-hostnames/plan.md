# Plan: hostnames and TLS for golden-path services (#3738)

The owner approved the spec on 2026-12-26. The maintainers hold it, so this folder has no `spec.md`; AC numbers refer
to it. Status lives on the suite board. Each batch is one PR, under 400 lines and at most 5 files. Later PRs edit their
row here instead of adding a second plan.

**Approach.** The `golden-paths` ApplicationSet sets each Ingress's host, TLS and issuer with a Kustomize patch. It reads
the domain and issuer from one new file, so no service repo or template names a domain (ADR-045). Hosts are
`<service>-<env>.apps.<domain.base>`, with `staging` and `prod` as `<env>`. A service needs an Ingress with its own name.

| Batch | What changes | Covers | Needs first |
| --- | --- | --- | --- |
| 1 | New `platform/deployment/values.yaml` with `domain.base` and `domain.tlsIssuer`. `platform/bootstrap/golden-paths-applicationset.yaml` reads it and patches the Ingress. New `tests/unit/test_golden_path_hosts.py`. `test_applicationset_generator_paths.py` learns that two git generators can share the template's keys. The file is named `values.yaml`, not `config.yaml`, because the manifest check already skips that name. **Progress:** in review. Not yet live (unverified) | AC9, AC11 | Owner's review: security, and an Argo CD manifest |
| 2 | Owner step, no PR: apply `platform/bootstrap` to k3s-lan, check it, then to AKS (KL-14) | AC1 to AC7, AC12 | Batch 1 merged |
| 3 | `templates/python-service/gitops-skeleton`: a new `base/ingress.yaml`, listed in `base/kustomization.yaml`. The new test covers the rendered skeleton, and `test_python_template_creates_gitops_repo.py` expects the Ingress | AC8 | Batch 1 merged |
| 4 | The three `templates/*-service/skeleton/k8s/ingress.yaml` files use the reserved `.invalid` domain instead of a made-up one, with a test | AC10 | Nothing |

Batches 3 and 4 don't wait for batch 2. #3738 closes when all four are done and AC1 to AC12 have evidence.

## Details that are easy to get wrong

- **Merge before applying.** The ApplicationSet reads the config file from `main`. After batch 2, a change to that file
  reaches both clusters without another apply.
- **Generators.** A matrix takes two, so the service configs and the config file go in a nested matrix. Both git
  generators set `path`; give the new one `pathParamPrefix: deployment`.
- **Patch.** Replace `/spec/rules/0/host`, add `/spec/tls`, and add the `cert-manager.io/cluster-issuer` annotation. The
  annotation needs an `annotations` map to exist, so the skeleton's Ingress must have one. The four live services do.
- **Skeleton host.** Use `.invalid` there too, with a `tls` block. The ApplicationSet replaces both.
- **The config file is temporary.** It uses the key names from the ADR-045 design. #3078 later generates it.

## Risks

- **All eight Ingresses change at once.** k3s-lan goes first, and AKS waits until AC6 and AC7 pass there.
- **Certificate requests.** Eight new names is far below Let's Encrypt's weekly limit, and the four platform hosts
  already use this issuer. If a certificate isn't Ready within 10 minutes, stop and read its Challenge before retrying.
- **Bootstrap drift.** `detect-bootstrap-drift.yml` may report a difference between the merge of batch 1 and batch 2.
- **k3s-lan names.** Public DNS points to AKS, so checks on k3s-lan use `--resolve` and the local CA.

**Revert:** revert batch 1, then the owner applies `platform/bootstrap` again. Read the maintainers' spec first: it has a
safer fallback for AKS.

## Out of scope

- The four older Applications on k3s-lan: #3795.
- GitOps repos for the Java and Node.js templates, which don't create one today. AC8 covers Python only.
- The hosts written in the four services' GitOps repos. The patch replaces them, so they can stay.

## Verification Strategy

**Tried on 2026-12-26**, read-only: `argocd appset generate` with this nested matrix and a host patch gave eight
Applications, each with its own host. It needs a literal `project`, because the CLI refuses a templated one. A separate
`kubectl kustomize` run set the host, TLS and issuer on a real service's Ingress, and changed nothing in a folder
without one.

**Batch 1, before the change.** The new test takes the patch from the ApplicationSet, fills in the values, and renders a
sample service for each environment. It must fail because the ApplicationSet has no patch:

```bash
uv run pytest tests/unit/test_golden_path_hosts.py -q
```

After the change it passes for the configured domain and for a second domain given only through the config (AC9). It must
also fail on an Ingress with no `tls`; paste that output in the PR (AC11). Then:

```bash
uv run pytest tests/unit/test_golden_paths_applicationset.py tests/unit/test_golden_paths_environments.py -q
kubectl kustomize platform/bootstrap > /dev/null
```

**Batch 2, by the owner**, from an up-to-date `main`. The diff must show only the `golden-paths` ApplicationSet. On
2026-12-26 k3s-lan also differed in `path-based-applications` (a Chaos Mesh entry); decide on that before applying.

```bash
kubectl --context k3s-lan diff -k platform/bootstrap
kubectl --context k3s-lan apply -k platform/bootstrap
```

An agent then runs the checks below, and the owner repeats both commands with `--context fawkes-dev-aks`.

```bash
ctx=k3s-lan   # then fawkes-dev-aks
kubectl --context "$ctx" get ingress,certificate -n staging
kubectl --context "$ctx" get ingress,certificate -n prod
kubectl --context "$ctx" -n argocd get applications -l app.kubernetes.io/managed-by=golden-paths-appset

# AKS: each host redirects to HTTPS, and its certificate verifies without -k
for s in python java nodejs beta-check; do for e in staging prod; do
  h="$s-fawkes-path-$e.apps.platform.ufawkes.dev"
  curl -s -o /dev/null -w "$h %{http_code} %{redirect_url}\n" "http://$h/"
  curl -s -o /dev/null -w "$h %{http_code} verify=%{ssl_verify_result}\n" "https://$h/"
done; done

# k3s-lan: the same hosts, checked against the local CA
kubectl --context k3s-lan -n cert-manager get secret fawkes-local-ca -o jsonpath='{.data.tls\.crt}' | base64 -d > lan-ca.crt
h=python-fawkes-path-prod.apps.platform.ufawkes.dev
curl -s -o /dev/null -w "%{http_code} verify=%{ssl_verify_result}\n" --cacert lan-ca.crt --resolve "$h:443:192.168.1.14" "https://$h/"
```

Run the k3s-lan check for all eight hosts. AC12 is a push to one golden-path repo whose PipelineRun and staging rollout
complete. Evidence for AC1 to AC4 goes to the maintainers; the rest goes on #3738.

**Batches 3 and 4.** Each new check fails first: batch 3 because the skeleton has no Ingress, batch 4 on the made-up
domain.

```bash
uv run pytest tests/unit/test_golden_path_hosts.py tests/unit/test_python_template_creates_gitops_repo.py -q
```
