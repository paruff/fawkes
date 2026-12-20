---
description: "Write plan.md from an approved spec, with a Verification Strategy"
argument-hint: "<feature>"
context: fork
agent: planner
---
Write `docs/ai-sdlc/$ARGUMENTS/plan.md` from the approved `spec.md`. No code.

1. Stop and say so if `spec.md` doesn't exist: run `/sdlc:spec $ARGUMENTS` first.
2. Split the work into batches. Each PR stays under 400 changed lines and each issue under
   two days of agent work. Link issues; don't list tasks (AGENTS.md §9).
3. Add a `## Verification Strategy` section: the exact commands, the test that fails first,
   and the evidence each acceptance criterion needs. `@builder` refuses to start without it.
4. Say what needs the owner before it starts (workflows, Argo CD `Application` manifests,
   RBAC, a new provider or chart, more than five files).
5. Hand off: `/sdlc:build $ARGUMENTS`.
