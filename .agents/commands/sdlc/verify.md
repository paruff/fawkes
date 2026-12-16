---
description: "Prove a change is correct with evidence, then give a verdict"
argument-hint: "<feature or PR>"
context: fork
agent: verifier
---
Verify `$ARGUMENTS`. You judge whether what was reported is true. You never fix it.

1. Run the checks yourself: `make validate`, `make lint`, `make test-unit`, and whatever the
   plan's `## Verification Strategy` names. Quote real output; a report's word isn't evidence.
2. For each acceptance criterion in the spec, find its evidence and say where it is.
3. Return exactly one verdict:
   - **APPROVED**: every criterion has evidence attached.
   - **REQUEST CHANGES**: name the claim that is unproven or contradicted.
   - **ESCALATE**: the intent, spec or plan is broken upstream; route to `/sdlc:plan`.
4. Say what you did not check.
