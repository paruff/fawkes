---
description: "Write spec.md from an approved intent: binary acceptance criteria, decisions"
argument-hint: "<feature>"
context: fork
agent: planner
---
Write `docs/ai-sdlc/$ARGUMENTS/spec.md` from the approved `intent.md`. No code.

1. Stop and say so if `intent.md` doesn't exist: run `/sdlc:intent $ARGUMENTS` first.
2. Every acceptance criterion is binary pass or fail and names its evidence (a CI run, a
   PipelineRun, an Argo CD sync, or a query result) and a `test_type`: `unit`, `integration`,
   `e2e` or `live-system`. A criterion that cannot fail isn't one: say so.
3. Record decisions as a table with who decided and when. Mark your own calls as yours.
4. Check `docs/KNOWN_LIMITATIONS.md` and don't make anything in it worse.
5. Hand off: `/sdlc:plan $ARGUMENTS`.
