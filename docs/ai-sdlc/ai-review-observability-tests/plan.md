# Plan: ai-code-review and ai-observability-dashboard BDD features become real tests

KL-19, paruff/fawkes#2705. `ai-code-review.feature` (19 scenarios) had no step definitions and never ran.
`ai-observability-dashboard.feature` (20 scenarios) had steps that mostly set a flag on a context object and asserted
it, or skipped without a Grafana URL.

- `services/ai-code-review/tests/unit/test_reviewer.py` (service pytest; `reviewer.py` had no tests): the review engine
  against a fake GitHub, RAG service and LLM via `httpx.MockTransport` (no new dependency). RAG is queried for the
  changed file types and capped at three results, a RAG outage degrades to no context, the LLM sees the RAG context and
  a truncated patch, LLM errors and unparseable output yield no comments, low-confidence comments are filtered and set
  the false-positive estimate, a review posts at most the comment limit with category and severity, the README
  documents the required configuration.
- `tests/unit/test_ai_observability_dashboard.py` (CI): title, sections, refresh, filters, critical-anomaly annotation;
  every metric the dashboard queries is emitted by anomaly-detection or smart-alerting, and every label it filters,
  groups or lists is declared on that metric; the timeline page calls an endpoint the service has.

Found, not fixed (strict `xfail`s): every review raises `ImportError` (relative imports beyond the `app` package), so
no review is ever posted and SonarQube findings are always empty; the `test_coverage` category is never run; SonarQube
dedup is never called (paruff/fawkes#2840). The "by service" pie groups by a label the counter does not have, and the
timeline UI is never served (paruff/fawkes#2841).

Not ported: retry with backoff, rate-limit handling and caching of unchanged files (not implemented; the feature
described intentions), accuracy and false-positive thresholds over 100 PRs (needs production data), Grafana rendering.
The deletions follow in separate PRs (size gate); the dashboard step file (873 lines) go with #2714.

## Verification Strategy

- ai-code-review: 28 pass, 4 xfail (`reviewer.py` 0% to 75% covered). Changing the confidence threshold, the comment
  cap, the patch cap, the RAG result cap and dropping RAG context from the prompt each failed one test; restored.
- Dashboard: 10 pass, 2 xfail. Renaming a metric or dropping a label in a service, renaming a section, and moving the
  anomalies route each failed one test; restored.
