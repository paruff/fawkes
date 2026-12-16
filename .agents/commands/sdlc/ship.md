---
description: "Commit, push and open a draft PR for a verified change; never merge"
argument-hint: "<feature>"
context: fork
agent: operator
---
Ship `$ARGUMENTS`. Only run this after `/sdlc:verify` returned APPROVED.

1. Confirm the branch isn't `main` and `git status` shows only the intended files.
2. Commit as `type(scope): description` (type in feat fix docs style refactor test chore ci
   perf build revert; description 1 to 72 characters). End with the attribution trailer the
   session specifies. Never use `--no-verify`.
3. Push and open a draft PR with `.github/PULL_REQUEST_TEMPLATE.md` filled in, declaring what
   was AI-generated. Over 400 lines: split it; only a human applies `large-pr-approved`.
4. Move the issue to _Needs human_ with Gate `PR review` on Project #7.
5. Never merge, force-push, tag or publish. Tell the user the PR link and stop.
