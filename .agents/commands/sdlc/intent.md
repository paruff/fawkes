---
description: "Write intent.md for a feature: who, job, why now, goals and non-goals"
argument-hint: "<feature>"
context: fork
agent: planner
---
Write `docs/ai-sdlc/$ARGUMENTS/intent.md`, and stop there. No spec, no code.

1. Read `docs/BACKLOG.md`, the roadmap (`docs/ai-sdlc/release-roadmap/plan.md`) and the goal
   issue for this feature. Don't ask what they already answer.
2. If the why or the user is unclear, ask one question at a time.
3. Write: who it's for, the job, why now, goals, non-goals, anti-goals (what would make it a
   failure even if it works), and the issue and milestone it traces to.
4. Commit nothing. Hand off: tell the user to run `/sdlc:spec $ARGUMENTS` once they approve it.
