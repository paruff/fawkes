# Plan: OpenBao docs, row 3 (#2530)

Vault was replaced by OpenBao (#2380, ADR-037), but five more files still describe Vault. This PR is row 3 of the
issue's PR table. It touches `charts/` and `platform/` only through READMEs; no manifest, template or code changes.

## Changes

- `charts/score-transformer/README.md`: the dev and prod overlay examples drop `VAULT_ADDR`; workloads read
  Kubernetes Secrets and never talk to OpenBao.
- `platform/devfiles/README.md`: "Vault Integration" (agent-injector annotations) becomes "Secrets in a Workspace":
  no OpenBao store serves workspace namespaces, so a workspace gets development values from a Kubernetes Secret that
  DevWorkspace mounts (`controller.devfile.io/mount-to-devworkspace`, `mount-as: env`).
- `docs/how-to/security/secrets-management.md`: the recommended tool is OpenBao with External Secrets (an
  ExternalSecret against the `openbao` ClusterSecretStore); the broken link to `platform/apps/vault/README.md` becomes
  ADR-037.
- `docs/how-to/security/github-oauth-setup.md`: method 3 stores the OAuth app with `scripts/put-secret.sh fawkes
  backstage-github-oauth`, the path the existing ExternalSecret `backstage-github-oauth` reads, with the keys Backstage
  reads (`clientID`, `clientSecret`).
- `docs/runbooks/azure-aks-validation-checklist.md`: the secrets check looks at OpenBao, the ClusterSecretStore and
  the ExternalSecrets instead of Azure Key Vault and a CSI driver, neither of which holds platform secrets.

## Verification Strategy

- The issue's check, `grep -niwH vault $FILES | grep -viE 'key vault|backup vault|recovery services|replac|vault-path'`:
  before, 22 matches across the five files; after, one, a link to `3-consume-vault-secret.md`, whose file name the
  issue says to keep.
- `mkdocs build --strict` exits 0, and the pre-commit hooks pass on the files.
- Names and keys are checked against `platform/apps/openbao-secrets/externalsecrets.yaml`,
  `platform/apps/backstage/backstage-application.yaml` and `scripts/put-secret.sh`. The DevWorkspace labels are
  checked against the OpenShift Dev Spaces "Mount Secrets" page. Not run on a cluster.
