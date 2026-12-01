# Intent: OpenBao holds the platform's secrets

Issue: #2380. Decision: [ADR-037](../../adr/ADR-037%20openbao-secrets-management.md).

HashiCorp Vault is licensed under the BSL, and its manifests in `platform/apps/`
were never deployed: no cluster ran Vault and nothing read from it. Secrets are
plain Kubernetes Secrets that `scripts/bootstrap-secrets.sh` creates, and the
tokens the owner pastes by hand are lost on every rebuild.

Wanted: OpenBao on every cluster, External Secrets syncing from it, and
`bootstrap-secrets.sh` writing generated values into it. Vault and its CSI
driver are deleted. No root token or unseal key is ever handed to a person.

Not wanted: high availability on the dev cluster, the CSI driver, the agent
injector, or a public OpenBao UI.

Owner decisions, 2026-12-01: do the full move; unseal with the built-in static
seal now, and move AKS to the Azure Key Vault seal later.
