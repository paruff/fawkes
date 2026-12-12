# SSO with GitHub identities for Grafana and Backstage (#2190)

Implements the decision in [ADR-043](../../adr/ADR-043-sso-github-identities.md); the owner approved the
Grafana and Backstage part on 2026-12-12. Part of Beta (#1805, AC-BETA-04).

This slice stores each app's GitHub OAuth client ID and secret in OpenBao and gets them to the cluster
through External Secrets: `monitoring/grafana-github-oauth` and `fawkes/backstage-github-oauth`, keys
`clientID` and `clientSecret`, the shape Argo CD already uses. Backstage's existing GitHub auth provider
now reads the new secret instead of the legacy, unused `backstage-oauth-credentials`.

Grafana's `auth.github` block follows (organisation: `uFawkes`). Sign-in is limited to that
organisation; the `approvers` team gets Editor, `developers` get Viewer, and anyone else is denied
(`role_attribute_strict`). Grafana's `root_url` becomes `https://grafana.platform.ufawkes.dev`, which the
OAuth app's callback (`https://grafana.platform.ufawkes.dev/login/github`) must match.

## Verification Strategy

- `pytest tests/unit/test_openbao_secrets.py tests/unit/test_sso_github_oauth.py` — written first and
  failing (no ExternalSecrets, Backstage still reading the old secret); passing after.
- After the owner runs the two `put-secret.sh` commands and Argo CD syncs: `kubectl -n monitoring get
  externalsecret grafana-github-oauth` and `kubectl -n fawkes get externalsecret backstage-github-oauth`
  both `SecretSynced True`.
- `helm template kube-prometheus-stack 93.11.1` with the Application's values — `[auth.github]` renders with
  the organisation, scopes and role mapping, and `GF_AUTH_GITHUB_CLIENT_ID` and `GF_AUTH_GITHUB_CLIENT_SECRET`
  come from `grafana-github-oauth` (`optional: true`, so a missing Secret leaves the admin login working).
- `tests/unit/test_grafana_sso.py` — written first, failing on the missing config, passing after.
- After Argo CD syncs and the Grafana ingress is up: sign in as `deilert00` (a `developers` member) and see
  Viewer; a GitHub user outside `uFawkes` is refused.
- Grafana ingress: `helm template` of kube-prometheus-stack 93.11.1 renders exactly one Ingress (class `nginx`,
  `letsencrypt-prod`, HTTPS redirect, host `grafana.platform.ufawkes.dev`, TLS secret `grafana-tls`) and
  `kubeconform` finds nothing invalid. After sync, once its DNS record points at the ingress-nginx load balancer,
  the Certificate becomes Ready and `https://grafana.platform.ufawkes.dev` shows the GitHub sign-in.
