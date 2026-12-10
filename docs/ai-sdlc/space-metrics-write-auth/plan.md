# Plan: space-metrics write routes require a token

`POST /api/v1/friction/log` and `POST /api/v1/surveys/pulse/submit` require `Authorization: Bearer <token>`: 401 for a
missing or wrong token, 503 when the service has none. The read routes are unchanged.

- `store-secrets.sh` generates the token into OpenBao; an ExternalSecret creates `fawkes/space-metrics-secrets`.
- The survey service, the only caller in the repo, reads the same Secret and sends the token.
- The smoke script and `validate-at-e3-002.sh` send it too.

## Rollout, in this order

1. Merge. The new pods wait for the Secret while the old ones keep serving.
2. Run `scripts/store-secrets.sh` against each cluster. It keeps every existing value and adds the new one.
3. Build the image from the merge commit and pin its tag in `platform/apps/space-metrics/deployment.yaml`.

## Verification Strategy

- Red: with only the setting added, 16 space-metrics cases got 200 instead of 401 or 503, and the survey client sent no
  header.
- Green: space-metrics `69 passed`, survey unit tests `26 passed`, `test_store_secrets.bats` 8 of 8.
- `scripts/smoke-service-image.sh space-metrics <image>` passes on an image built from this branch, against Postgres.
- After rollout: a `POST` without a token to each route answers 401.
- Image `70dcb58a` (amd64, built from the #2961 merge commit) passes `scripts/smoke-service-image.sh space-metrics`.
