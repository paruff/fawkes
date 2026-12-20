# Plan: harden the deferred services and the MCP Kubernetes server after the audit

Traces to the audit findings fixed in `fix(services): harden auth, persistence, and input limits`. The services
under `services/` (feedback, friction-bot, insights, nps, smart-alerting, devex-survey-automation) and
`infra/mcp-k8s-server/` accepted requests without a shared bearer token, kept state in process memory, or took
unbounded input. This change fails closed on a missing token (503), checks the token in constant time, moves
suppression state into Redis, and bounds request sizes. Their manifests under `platform/apps-deferred/`,
`services/nps/k8s/` and `infra/kubernetes/apps/mcp-k8s-server/` gain the token Secret and the env wiring.

Follow-up fixed on top: `hmac.compare_digest` raises `TypeError` on a non-ASCII `str`, which would have turned a
malformed `Authorization` header into a 500. All five token checks now compare bytes and answer 401.

Secrets in the new manifests are empty placeholders; the values come from OpenBao through External Secrets.
Files exceed the five-file guideline and the 400-line gate because the same fix applies to six services; the PR
needs `large-pr-approved` from a human.

## Verification Strategy

- Each service's unit tests pass: smart-alerting 76, friction-bot 22, feedback 70, insights 40 (acceptance tests
  need Docker and are skipped locally), nps 29, devex-survey-automation 27.
- The non-ASCII bearer-token test went red with a 500 (or `TypeError`) in all five places before the fix and is
  green after it.
- The suppression tests share no state: each fixture builds its own `FakeServer`.
- `pre-commit run` is clean on every changed file.
