# Plan: feedback-automation stays Gherkin, with real steps that run in CI

KL-19, paruff/fawkes#2712. The old feature (19 scenarios) had no step definitions. It moves next to its service
(`services/feedback/tests/acceptance/`), sharing the feedback-widget fixture (#2869): the real service on a throwaway
PostgreSQL, now with GitHub search and the Mattermost webhook also faked at their HTTP APIs.

Nine scenarios against the admin API: triage priority, milestone and labels (three examples: a critical security bug,
a nice-to-have docs request, performance feedback); a repeat of an open issue is flagged and not recommended; the
automation files issues for open feedback, links them, moves them to in progress, skips the duplicate and tells
Mattermost (issues, duplicate, summary); it honours its limit; it refuses without GitHub; it still files issues with
notifications off.

Known gaps, strict xfails with defect issues:

- `@known-gap-2870`: urgent feedback does not alert anyone on submission (`notify_high_priority_feedback` is never
  called).
- `@known-gap-2871` (added to the widget feature): the sentiment metric queries a column that does not exist, so
  `feedback_sentiment_score` is never exported.

Not ported: keyword, sentiment and category score internals (already covered by `tests/unit/test_ai_triage.py`; the
examples above exercise them end to end); "errors are handled gracefully" (no input reaches that branch through the
API without corrupting the database).

## Verification Strategy

- `18 passed, 2 xfailed`; `--runxfail` fails both gaps on their own assertions.
- Red: in `app/ai_triage.py` P0 mapped to "Next Sprint", a 0.99 similarity threshold, no security label; in
  `app/main.py` leaving filed feedback "open", ignoring the limit, skipping the GitHub check; in `app/notifications.py`
  ignoring the switch: 6 scenarios failed. Fixing the column in `app/metrics.py` turned #2871 into a strict XPASS
  failure. All restored.
