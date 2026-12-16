---
description: "Review a diff against REVIEW.md and report findings by severity"
argument-hint: "<PR number or branch>"
context: fork
agent: verifier
---
Review `$ARGUMENTS` using `REVIEW.md`. Comment only: never approve, request changes through
the API, or merge.

1. Read the diff, the linked issue and `docs/ai-sdlc/<feature>/`. Set the risk tier from the
   paths the diff touches (`REVIEW.md`, "Risk sets the depth").
2. Look for what failure means in each area (`REVIEW.md`, "What failure looks like here").
3. Each finding: severity, `file:line`, the defect in one sentence, and the concrete failure.
   Mark bugs the diff didn't introduce as Pre-existing. Fix the class: list every instance.
4. At most three Minor findings. Skip what `pre-commit` already enforces.
5. Start with the verdict (`Clean`, or the count by severity). End with what you didn't check.
