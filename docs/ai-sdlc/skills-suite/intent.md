# Intent: measure skill usage against rework

**Traces to:** issue #2747 (skills-suite optimization)

## Problem

The `.agents/skills/` suite has no pass/fail signal. Nobody can say which skills
agents load, or whether a skill lowers or raises rework. Fawkes measures its own
delivery with DORA; its agent skills are the one part of the process left unmeasured.

## Desired outcome

`scripts/weekly-metrics.sh` reports rework per skill next to the overall rework rate,
so a skill that raises rework can be cut or fixed on evidence.

## Constraints

- Reuse what exists: the `Co-Authored-By: Claude` AI-assisted signal and the 7-day
  fix/revert follow-up definition in `weekly-metrics.sh`. No new rework definition.
- Works for every agent route (`claude-code`, `opencode`), not only Claude Code.
- No new telemetry service, no per-session upload, no extra GitHub API calls per PR.

## Non-goals

Measuring whether a skill was *followed*, or its effect on cost or speed.
