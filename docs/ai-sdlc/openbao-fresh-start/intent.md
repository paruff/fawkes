# Intent: start OpenBao fresh on AKS and k3s-lan

**Who:** the platform owner, who runs every mutating step on the shared clusters, and the second reviewer of `infra/` and
`platform/` changes.

**Job:** get the OpenBao policies and roles that only exist on a first start (`roles-admin`, `external-secrets-staging`,
`external-secrets-prod`) onto the two running OpenBao instances, without losing a stored secret.

**Why now:** both instances started before #2529 and #3371 (AKS 2026-12-01, k3s-lan 2026-12-08). Neither has `roles-admin`, so
`scripts/apply-openbao-roles.py` fails at login (`invalid role name "roles-admin"`), the per-environment stores cannot work
(#3428, moved out of the app by #3431), and a stray cosign key version on AKS cannot be destroyed. ADR-037 names one last fresh
start as the way out.

**Goals**
- Both OpenBao instances have `roles-admin` and the per-environment roles, and roles change later without a wipe.
- Every stored secret has the same value afterwards, shown by comparing checksums, not by trust.
- The old data volume survives until the owner chooses to remove it.

**Non-goals**
- Moving AKS to the Azure Key Vault seal (a separate follow-up).
- Running more than one OpenBao replica.
- Rotating any secret.
