# Plan: Dex test login on the dev clusters

The member journeys (`tests/acceptance/member_journeys`) need to sign in the way a person does,
with no GitHub test account on the dev clusters. The owner chose a Dex test login (2026-12-20), a
dev-only exception to ADR-043: Dex keeps three local users (developer, approver, neither team), and
Argo CD maps them by email to the roles the GitHub teams get. Production keeps GitHub only.

`scripts/store-secrets.sh` generates each user's password and bcrypt hash into OpenBao; External
Secrets brings them to `argocd/argocd-dex-test-users`, which Dex reads as
`$argocd-dex-test-users:<role>-hash`. Nothing secret is in git. AKS keeps its GitHub connector and
adds the local users (`infra/azure-argocd/values-aks.yaml`); the LAN k3s turns Dex on with only the
local users (`infra/terraform/argocd/values-lan.yaml`), since it has no GitHub OAuth app. Grafana and
Backstage still sign in with GitHub only; moving their dev sign-in to Dex is a later slice.

Argo CD builds Dex's config from `dex.config` and refuses it with "malformed Dex configuration
found" when `connectors` is not a list (`util/dex/config.go`, v3.6.6); `argocd-server` and
`argocd-dex-server` then crash-loop. The LAN has no connector, so its `dex.config` carries
`connectors: []`. Without it, applying `values-lan.yaml` to k3s-lan broke Argo CD on 2026-12-21.

`scripts/ignite.sh` installs Argo CD on every cluster (owner, 2026-12-20), but always with the base
values only. Its Argo CD step now adds each cluster's own values file by kube context (`k3s-lan` ->
`values-lan.yaml`, or `ARGOCD_EXTRA_VALUES`), stops if a named file is missing, and waits for Dex
where a cluster turns it on.

## Verification Strategy

- `pytest tests/unit/test_dex_test_login.py`: both clusters list the three users with hashes taken
  from the Secret, no bcrypt hash is committed, RBAC maps developer and approver by email and gives
  the outsider nothing, AKS keeps GitHub, the LAN turns Dex on, and the Secret is generated and synced.
  `test_dex_config_has_a_connectors_list` fails for the LAN values without `connectors` and passes
  with `connectors: []`; `helm template` of chart 10.20.9 with both values files renders it as a list.
- `bats tests/bats/unit/test_ignite_argocd_values.bats`: k3s-lan gets the LAN values, other
  contexts only the base, the override and the missing-file stop work.
- After the owner applies Argo CD on each cluster and runs `scripts/store-secrets.sh`: the LAN smoke
  report shows `argocd-dex-server` ready and Dex answering with its issuer, and signing in as each
  test user shows the expected applications and sync rights.

## Follow-up: the LAN Argo CD address (2026-12-22)

The nightly LAN release gate failed `test_dex_answers_with_its_issuer_over_the_public_host` with
"connection refused": `values-lan.yaml` never set `configs.cm.url`, so Argo CD and Dex used the base
`global.domain` `argocd.127.0.0.1.nip.io`, which sends the runner to itself. The LAN values now set
`global.domain`, `server.ingress.hosts` and `configs.cm.url` to `argocd.192.168.1.15.nip.io`, the LAN
ingress-nginx LoadBalancer IP the owner read on 2026-12-22, over http (the LAN ingress has no TLS).

Verification:
- `pytest tests/unit/test_dex_test_login.py::test_lan_address_is_the_lan_ingress_not_loopback`:
  red on the old values (no `url`), green now.
- After the owner reruns ignite on k3s-lan: `curl -s http://argocd.192.168.1.15.nip.io/api/dex/.well-known/openid-configuration | jq -r .issuer`
  prints `http://argocd.192.168.1.15.nip.io/api/dex`, and the next LAN release gate passes the Dex check.
- Risk: a router or DNS filter with rebind protection may refuse a public name that resolves to a
  private IP. If the name does not resolve on the LAN, a hosts entry or a LAN DNS record is the fallback.
