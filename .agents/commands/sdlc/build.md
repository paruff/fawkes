---
description: "Build the next batch of a plan, test first"
argument-hint: "<feature> [batch]"
context: fork
agent: builder
---
Build the next batch of `docs/ai-sdlc/$ARGUMENTS/plan.md`.

1. Stop and route to `/sdlc:plan` if `plan.md` has no `## Verification Strategy`.
2. Write the test first. Run it. Confirm it fails for the reason you expect, not an
   unrelated one. Then write the minimum to pass it.
3. Touch only what the batch needs. If the code must deviate from the plan, change the plan
   in the same diff and say why.
4. Run the whole suite (`make test-unit`), not only your file, and report any failure by name.
5. Don't edit `.github/workflows/`, `AGENTS.md` or Argo CD `Application` manifests. Stop and ask.
6. Don't commit or open a PR. Hand off: `/sdlc:verify $ARGUMENTS`.
