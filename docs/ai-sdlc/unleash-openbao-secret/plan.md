# Plan: Unleash's admin password and API tokens come from OpenBao (#2717)

`platform/apps-deferred/unleash/deployment.yaml` committed `Secret/unleash-secret` with placeholder
values (`changeme-...`) for the admin password and both API tokens. Un-deferring Unleash as it stood
would have deployed with publicly known credentials. The owner approved one PR of 6 files for this
(Slack, 2026-12-19, option A), as a draft for his security review.

- `scripts/store-secrets.sh` generates `fawkes/unleash-secret` in OpenBao: a 48-hex-character admin
  password, plus admin and client API tokens in Unleash's `<project>:<environment>.<secret>` format
  (`*:*.<64 hex>` and `*:development.<64 hex>`). It's create-only, like every other generated secret.
- `platform/apps/openbao-secrets/externalsecrets.yaml` syncs it into `Secret/unleash-secret` in
  `fawkes`, the same way as `db-unleash-credentials`.
- The committed Secret is removed from the Unleash manifest, and a comment says where it comes from.
- `test_no_placeholder_credentials_are_committed` is rewritten as the issue asks, and its strict
  `xfail` is removed. The two tests that counted resources now count one more stored secret, or one
  fewer committed Secret.

Not changed: `openbao/openbao-unseal-key` and every other secret. `README.md` and
`validate-unleash.sh` in the Unleash folder still describe creating the Secret by hand; that's a
follow-up, to keep this PR at 6 files.

## Verification Strategy

```bash
! grep -rn 'changeme' platform/apps-deferred/unleash/*.yaml
uv run --no-project --python 3.13 --with pytest --with pytest-asyncio --with pyyaml --with jinja2 \
  --with jsonschema python -m pytest -q tests/unit/test_unleash_manifests.py
bats tests/bats/unit/test_store_secrets.bats
```

- Red first: with only the test changes, `test_no_placeholder_credentials_are_committed` failed, and
  2 bats cases failed (the stored-secret count, and the new Unleash-format case).
- Green: 12 unit tests passed, 11 of 11 bats cases, and `test_store_secrets_create_only.bats` 2 of 2.
  `grep changeme` finds nothing.
- No secret value is written to Git or to a log. The tests use the stubbed OpenBao store.
