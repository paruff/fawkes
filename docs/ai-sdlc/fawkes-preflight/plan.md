# Plan: one "is Fawkes ready?" preflight for test runs and deployments

Before a test run or a deploy, the gaps show up one at a time: a secret that never synced, Dex
without its test users, a Kyverno policy not ready, a cluster that is off. `scripts/preflight.sh`
(`make preflight`) checks every prerequisite on each cluster in one read-only pass and prints, under
each failed check, the step that fixes it: the `store-secrets.sh` run or the documented
`put-secret.sh` line for an unsynced secret, the Argo CD values to apply for Dex, the command that
shows why an application or policy is not ready. `--for test` and `--for deploy` decide which
failures block; `--cluster aks|lan|all` picks the clusters; `--plan` adds a `terraform plan
-lock=false` of `infra/azure` for a deploy. Goal: #3415.

What it checks per cluster: kube context and API, nodes (a node tainted `fawkes.io/intermittent`
may sleep), Argo CD applications (on the LAN, `scripts/lib/lan-required-apps.txt`), the `openbao`
ClusterSecretStore and every ExternalSecret, Dex and the `argocd-dex-test-users` keys, Kyverno and
its ClusterPolicies, cert-manager certificates, the Argo CD, Grafana and Backstage front doors.
Locally: the tools the purpose needs, and for a deploy on AKS the dev tfvars and an Azure login.

It never writes: kubectl `get` only, Secrets read for key names only, Terraform never applied.

The LAN has no GitHub OAuth app: its Dex carries only the three test users, and Backstage and Grafana
run without their sign-in Secret. So on the LAN the `argocd-github-oauth`, `backstage-github-oauth`
and `grafana-github-oauth` ExternalSecrets only warn when unsynced (`PREFLIGHT_LAN_OPTIONAL_SECRETS`);
on AKS, where people sign in with GitHub, they still block.

Preflight also checks every `ClusterSecretStore`, not only `openbao`: a store that cannot log in (such as
`openbao-staging` and `openbao-prod` on an OpenBao that has no such roles, #3428) fails by name with the command that
shows why, because it holds its Argo CD application Degraded. A store list that cannot be read fails too.

The fix for an unsynced secret names the OpenBao path its ExternalSecret reads, not the ExternalSecret's own
name: `monitoring/grafana-dex-oauth` reads `argocd/argocd-grafana-dex`, so its fix is `store-secrets.sh`.

## Verification Strategy

- `bats tests/bats/unit/test_preflight.bats` (kubectl, curl, az and terraform stubbed): ready
  exits 0; each failure exits 1 and prints its fix; generated secrets point to `store-secrets.sh`,
  hand-put ones to the documented `put-secret.sh` line, both by the path the ExternalSecret reads; optional secrets only warn; test and deploy
  block on different checks; every kubectl call is a read; no secret value is read; the plan never
  takes the lock or applies.
  A ClusterSecretStore that is not ready blocks and is named, all stores ready passes, and a store list that cannot
  be read fails.
  The three GitHub OAuth secrets only warn on the LAN, still block on AKS, and any other unsynced LAN
  secret still blocks.
- Run by hand on `k3s-lan` and `fawkes-dev-aks` (`make preflight`, `make preflight FOR=deploy
  CLUSTER=aks PLAN=1`): the failures it lists match what the LAN smoke report and Argo CD show.
