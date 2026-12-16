# Plan: dora-metrics asks GitHub for release PRs only

`services/dora-metrics` published no gauge on k3s-lan: every refresh raised `merged PR list hit the limit of 500`
(#3152). It asked for every PR merged in the last 30 days, and paruff/fawkes merged 557 of them (about 18 a day), then
kept only the few whose title starts with `chore(main): release`. The first refresh failed, so there was no earlier
snapshot and `/metrics` carried only `fawkes_repo_dora_refresh_failures_total`.

The collector now sends the filter to GitHub:

- `list_merged_prs` takes an optional `title_prefix`. With it, the search is
  `merged:<since>..<until> in:title "<prefix>"`. Without it, only the date range changes: both bounds, not just the
  lower one.
- GitHub matches title words, not a prefix, so the collector still checks `startswith` before it runs `gh pr view`
  for a PR's commits. That also cuts the per-PR calls from every PR in the window to the release PRs.
- `main._compute_metrics` passes `RELEASE_TITLE_PREFIX`.
- The guard stays: a full page of 500 still raises, so a truncated list never becomes a number.

## Rollout

Merge. The dora-metrics CI runs the golden path, which builds the image and opens the GitOps pin PR. After that PR
merges and the pod restarts, the first refresh publishes `fawkes_repo_deployment_frequency_per_day`.

## Verification Strategy

- Red: four new cases in `services/dora-metrics/tests/test_github_collector_query.py` failed on the old code
  (`unexpected keyword argument 'title_prefix'`, and a search of `merged:>=2026-01-01`).
- Green: all 14 service tests pass on python:3.13.15-slim, including the existing truncation test.
- Live query, read-only: the old search returns 557 PRs for 2026-11-16..2026-12-16; the new one returns 4, all starting
  with `chore(main): release`.
- After rollout: `/metrics` on k3s-lan carries `fawkes_repo_deployment_frequency_per_day` and the failure counter stops
  rising.
