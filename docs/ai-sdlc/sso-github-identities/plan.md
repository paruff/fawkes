# SSO with GitHub identities for Grafana and Backstage (#2190)

Implements the decision in [ADR-043](../../adr/ADR-043-sso-github-identities.md); the owner approved the
Grafana and Backstage part on 2026-12-12. Part of Beta (#1805, AC-BETA-04).

This slice stores each app's GitHub OAuth client ID and secret in OpenBao and gets them to the cluster
through External Secrets: `monitoring/grafana-github-oauth` and `fawkes/backstage-github-oauth`, keys
`clientID` and `clientSecret`, the shape Argo CD already uses. Backstage's existing GitHub auth provider
now reads the new secret instead of the legacy, unused `backstage-oauth-credentials`.

Grafana's `auth.github` block lands in the next PR, because it must restrict sign-in to the adopter's
GitHub organisation and that name is not recorded yet.

## Verification Strategy

- `pytest tests/unit/test_openbao_secrets.py tests/unit/test_sso_github_oauth.py` — written first and
  failing (no ExternalSecrets, Backstage still reading the old secret); passing after.
- After the owner runs the two `put-secret.sh` commands and Argo CD syncs: `kubectl -n monitoring get
  externalsecret grafana-github-oauth` and `kubectl -n fawkes get externalsecret backstage-github-oauth`
  both `SecretSynced True`.
