# Plan: measure skill usage against rework

**Traces to:** [`intent.md`](intent.md) | [`spec.md`](spec.md) | **Issue:** #2747

## Issues

Implementation issues, each under two days. Status lives on Project #7.

- #3059 Document the `Skills-Used` trailer
- #3060 Print the trailer from a Claude Code transcript: `scripts/skills-used-trailer.py <session.jsonl>`,
  tested by `tests/unit/test_skills_used_trailer.py`. It sees the model's own `Skill` calls in that file, not skills
  a person starts by typing `/name` or calls made inside subagents
- #3061 Report rework per skill in `weekly-metrics.sh`
- #3062 Fix-or-cut review (after two weekly reports)

Order: #3059, then #3060 and #3061 in parallel, then #3062.

## Verification Strategy

This issue ships documents only. Each implementation issue is verified test-first:
fixture transcript for #3060, fixture PR JSON for #3061, `--dry-run` showing the
table, `shellcheck`/`shfmt` clean. The per-skill table is read relative to baseline,
never as an absolute rate (see the spec's known limits).

## Progress

- 24 Dec 2026: #3059, the `Skills-Used` trailer is documented in `commit-message-format` and
  `docs/PR_STANDARD.md`, with the spec's example. Commit Lint reads only the subject line, and this
  PR's own commit carries the trailer.
- 26 Dec 2026: #3061, `scripts/weekly-metrics.sh` prints and writes rework per skill over 28 days, with
  coverage and `n<5` below five PRs (AC-SKILL-01, 02, 04). Tested by `tests/bats/unit/test_weekly_metrics.bats`
  on `tests/fixtures/weekly-metrics/prs.json`; on that fixture the overall 7-day rate is 75.0 % (3/4), the same
  as the script on main.
