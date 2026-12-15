# Plan: Valkey 9.2.1 to 9.2.2 for smart-alerting

Traces to AC-BETA-06 (no high or critical finding in a deployed image), goal #3054, epic #1805, under the
owner's approval of version bumps (2026-12-15). Trivy (HIGH+CRITICAL): `valkey/valkey:9.2.1-alpine` has 3
findings, `9.2.2-alpine` has 0. Only the image tag in `services/smart-alerting/k8s/redis.yaml` changes.

## Verification Strategy

- `tests/unit/test_smart_alerting_deploy.py::test_redis_is_pinned_and_hardened` expects 9.2.2. Written red first.
- Patch release of the same minor line; the hardened security context is unchanged and tested.
- After deploy: the redis pod is Ready and smart-alerting still reaches it (`/health`).
