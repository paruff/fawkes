# Spec: measure skill usage against rework

**Traces to:** [`intent.md`](intent.md) | **Plan:** [`plan.md`](plan.md) | **Issue:** #2747

## What is observable today (discovery)

| Source | What it shows | Gap |
|---|---|---|
| `skill-router` (`routing.yaml`, `tests/routing_cases.yaml`) | Which skill *should* win a request, checked offline by `_eval/routing_eval.py` | Records nothing at run time |
| Claude Code transcripts (`~/.claude/projects/*/*.jsonl`) | Every `Skill` tool call (`input.skill`) per session, with session id and branch | Local to one machine; no link to a PR; other agents (opencode) leave none |
| `observability` skill "Agent telemetry" (`agent.skill.loaded`, `.agents/logs/*.jsonl`) | A designed schema | Not implemented: `.agents/logs/` does not exist, no code emits the spans |
| `.agents/memory/skill-log.md` | Hand-kept table of use and "helped?" | One placeholder row; nothing fills it in |
| `weekly-metrics.sh` | AI-assisted PRs (commit trailer `Co-Authored-By: Claude`) and rework (a `fix`/`revert` PR merged within 7 days). Fetches every commit body for AI PRs in the window | Rework is per PR, never per skill |

The missing link is **PR to skills used**. Everything else exists.

## Decisions

| ID | Question | Answer |
|---|---|---|
| D1 | What is the signal? | A commit trailer `Skills-Used: <skill>[, <skill>...]` (or `Skills-Used: none`). Agents add it to the commit(s) of a PR when they loaded a skill from `.agents/skills/` or a superpowers skill. |
| D2 | Why a trailer, not a PR label or span? | It travels with the commit, works for any agent, is in data `weekly-metrics.sh` already fetches (`messageBody`), and survives squash merges (the squash body carries the commit bodies). Labels need a name per skill (106 and growing); spans need a collector and are lost if it is down. |
| D3 | Who writes it? | The agent, following `commit-message-format`. For Claude Code a helper prints the line from the session transcript, so it is not recalled from memory. |
| D4 | What about commits with no trailer? | Counted as `unknown`, never as `none`. The report shows coverage (PRs with a trailer ÷ AI-assisted PRs) so a low number is visible. |
| D5 | Window? | Rolling 28 days for the per-skill table (7 days gives too few PRs per skill); overall rate stays 7 days. |
| D6 | When is a skill judged? | Only with n >= 5 PRs. Below that it shows `n<5` with no verdict. |

## Design

**Capture.** Subject line stays `type(scope): description`. Trailer goes in the body,
next to `Co-Authored-By`:

```
fix(ci): pin the setup-python action to a SHA

Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
Skills-Used: github-actions, commit-message-format
```

Skill names are the directory names under `.agents/skills/`, or `plugin:skill` for
plugin skills. Names are lower-case, comma-separated.

**Compute.** In the Python block of `weekly-metrics.sh`, for each AI-assisted PR in
the 28-day window, union the `Skills-Used` names over its commits. Reuse the existing
`reworked` test for that PR. Then group:

- per skill: PRs that list it, how many were reworked;
- baseline: PRs with `Skills-Used: none`;
- coverage: PRs with a trailer ÷ all AI-assisted PRs.

**Report.** A new table in `docs/METRICS.md`, below the weekly baseline:

| Skill | PRs | Reworked | Rework rate | vs baseline |
|---|---|---|---|---|

"vs baseline" is the difference to the all-AI-PR rate in the same window, in points.
The existing rate is an upper bound (time proximity, not file overlap) and runs high
(98 % on 2026-09-16), so **only the relative column is read**, never the absolute one.

**Decision rule.** A skill above baseline by 15 points or more at n >= 5 for two
consecutive reports is opened as a "fix or cut" issue.

## Worked example (illustrative numbers, not measured)

Window of 28 days, 40 AI-assisted PRs, 36 with a trailer (coverage 90 %). Overall
rework 30.0 % (12/40).

| Skill | PRs | Reworked | Rework rate | vs baseline |
|---|---|---|---|---|
| commit-message-format | 20 | 4 | 20.0 % | -10.0 |
| github-actions | 8 | 5 | 62.5 % | +32.5 |
| adr-writer | 3 | 1 | n<5 | n<5 |
| none | 10 | 3 | 30.0 % | 0.0 |

`github-actions` is 32.5 points above baseline at n=8, so it is flagged. If the next
report agrees, an issue "fix or cut: github-actions" is opened. Before cutting, check
confounding: workflow PRs are riskier than average, so compare against other workflow
PRs without the skill, not only the global baseline.

## Known limits

- Correlation, not cause: a skill may be loaded for hard tasks. The decision rule
  triggers a review, never an automatic cut.
- Self-reported: an agent may omit or over-list skills. The Claude Code helper (D3)
  reduces this; coverage (D4) exposes the rest.
- Inherits the upper-bound rework definition of `weekly-metrics.sh`.

## Acceptance criteria

- **AC-SKILL-01** A commit with `Skills-Used:` is parsed per PR; one without is `unknown`.
- **AC-SKILL-02** `weekly-metrics.sh --dry-run` prints the per-skill table and coverage.
- **AC-SKILL-03** `commit-message-format` documents the trailer; `ci-commit-lint.yml`
  still accepts the commit.
- **AC-SKILL-04** A skill with n < 5 shows no verdict.
