# ADR-037: OpenBao for Secrets Management

## Status

Accepted 2026-09-16; implemented 2026-12-01 (#2380).

How it was built differs from the Decision below, which assumed a running Vault:

- Vault was never deployed, so nothing was migrated; its manifests were deleted.
- One OpenBao replica per cluster, not HA. It unseals with the built-in static
  seal (a key in Secret `openbao/openbao-unseal-key`) and initializes itself, so
  no root token or recovery key exists. Moving AKS to the Azure Key Vault seal is
  a follow-up.
- No agent injector or CSI driver: External Secrets is the only consumer.
- Plan and verification: [`docs/ai-sdlc/openbao/plan.md`](../ai-sdlc/openbao/plan.md).

### Changing roles and policies after first start (2026-12-21, #2529)

OpenBao applies its `initialize` blocks once, on first start, and then revokes the root token,
so no token can change `sys/` afterwards. Adding a role (such as the per-environment External
Secrets roles from #2601) on a running cluster used to mean wiping OpenBao's volume and every
stored secret with it. The owner chose, on 2026-12-21, a scoped admin role:

- Self-init also creates a `roles-admin` policy and a Kubernetes auth role of the same name,
  bound only to the service account `openbao/openbao-roles-admin`. The policy may create, read,
  update and list `sys/policies/acl/*` and `auth/kubernetes/role/*`, and is denied its own
  policy and role. It has no access to `secret/`, mounts or auth methods.
- The desired policies and roles live in Git, in one file that both self-init and a script read;
  a unit test keeps the two in step. The script, run by the owner, logs in as `roles-admin` with
  a short-lived token (as `put-secret.sh` does for `secrets-writer`) and applies the file.
- Not chosen: a root token on demand (`operator generate-root` needs recovery keys, which the
  static seal does not create), and wiping to change a role (loses every stored secret each time).
- Risk accepted: `roles-admin` can write a policy that reads `secret/`, so it is as strong as
  the secrets themselves. Only someone who can create tokens for its service account in the
  `openbao` namespace can use it, and that person can already exec into the OpenBao pod.
- The running cluster gets `roles-admin` from self-init, so it needs one last fresh start
  (re-store secrets with `store-secrets.sh` and the hand-put ones with `put-secret.sh`).
  After that, roles change without a wipe.

## Context

[ADR-015](ADR-015%20vault%20deployment.md) chose HashiCorp Vault for centralized secrets
management in HA mode with Kubernetes Auth, Vault Agent Sidecar, and CSI Secret Store
Driver injection. `AGENTS.md` §5 already states "Vault replaced with OpenBao (MPL-2.0)"
as platform policy, ahead of the actual cutover — this ADR is the decision record that
statement was missing.

### Why Move Off HashiCorp Vault

HashiCorp re-licensed Vault (and its other products) from MPL 2.0 to the Business Source
License (BSL) in August 2023. BSL is not OSI-approved open source: it restricts
competing commercial use and converts to MPL only after a delay period per release.
Fawkes is built as an open-source reference IDP (`AGENTS.md` §1) — shipping a BSL-licensed
core dependency conflicts with that positioning regardless of Fawkes' own non-competing
use case.

OpenBao is the Linux Foundation-governed fork of Vault's last MPL-2.0-licensed release,
maintained by ex-HashiCorp and community contributors, API-compatible with Vault's
Kubernetes Auth Method, Agent Sidecar, and CSI Provider interfaces that ADR-015 already
depends on.

## Decision

**OpenBao replaces HashiCorp Vault as Fawkes' secrets management backend.**

- API compatibility means ADR-015's architecture (HA mode, Kubernetes Auth Method, Agent
  Sidecar injection, CSI Secret Store Driver, coexistence with External Secrets Operator)
  carries over largely unchanged — this is a binary/Helm-chart swap, not a re-architecture.
- Migration path: deploy OpenBao alongside Vault, migrate secrets, cut over consumers
  (ESO `SecretStore` references, CSI `SecretProviderClass` references), then decommission
  Vault — mirroring this session's DevLake decommission pattern (parallel run, live-prune,
  not a hard cutover).
- No hardcoded credentials in Git or CI either way (`AGENTS.md` §5) — this constraint is
  unchanged by the migration.

## Consequences

### Positive

- Removes a BSL dependency from an open-source reference platform.
- No architectural rework — ADR-015's HA/Auth/injection design is reused as-is.

### Negative

- Migration effort: secrets re-provisioned, consumers re-pointed, a cutover window where
  both systems must be reconciled.
- OpenBao's plugin/community ecosystem is younger than Vault's — enterprise Vault features
  (some namespaces/replication tooling) may lag or differ.

## Related Decisions

- Supersedes (pending implementation) [ADR-015: HashiCorp Vault](ADR-015%20vault%20deployment.md)
- `AGENTS.md` §5 "Secrets Management (OpenBao)" — states the target policy this ADR
  formalizes
