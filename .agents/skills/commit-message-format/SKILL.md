---
name: commit-message-format
description: Use before running `git commit` on this repo — the subject line format is enforced by CI and a bad one blocks the whole PR from merging.
when_to_use:
- about to run git commit on this repo
- writing a commit message
when_not_to_use:
- writing a PR title or body (see the pr skill)
- rewriting history on a shared branch
inputs:
  subject:
    type: string
    description: proposed commit subject line
outputs:
  subject:
    type: string
    description: subject matching the CI regex, 1-72 chars after the type
escalation: If the subject cannot fit 72 characters, move detail into the body; if a bad subject was already pushed, report it and ask before force-pushing
---

# Commit Message Format

This repo's `ci-commit-lint.yml` check runs this exact regex against every
commit in a PR (not just the PR title, not just the latest commit — every
one):

```
^(feat|fix|docs|style|refactor|test|chore|ci|perf|build|revert)(\(.+\))?: .{1,72}$
```

One commit that doesn't match fails the whole PR's Commit Lint check, even
if every other commit and the actual code change is fine.

## Process

Before running `git commit`:

1. Pick a `type`: `feat fix docs style refactor test chore ci perf build revert`.
2. Optionally add `(scope)` — a short parenthesized area, e.g. `(security)`, `(ci)`.
3. Write the description in **1–72 characters**. Count it — don't guess. A
   precise-but-long subject ("fix(ci): correct the model provider id, wire
   up multiple new provider keys, and add debugging skills") still fails.
   Move detail into the commit body below the subject line instead.
4. If an agent wrote the commit, end the body with a `Skills-Used:` trailer
   (see below).

## Skills-Used trailer

Agents add one trailer line to the body of each commit in a PR, next to
`Co-Authored-By`. It lists the skills the agent loaded for the work, so the
weekly report can compare rework per skill
(`docs/ai-sdlc/skills-suite/spec.md`).

```
fix(ci): pin the setup-python action to a SHA

Co-Authored-By: Claude Sonnet 5.5 <noreply@anthropic.com>
Skills-Used: github-actions, commit-message-format
```

- Names are the directory names under `.agents/skills/`, or `plugin:skill`
  for a plugin skill, lower-case and comma-separated.
- Write `Skills-Used: none` when no skill was loaded. A commit with no
  trailer counts as `unknown`, not as `none`.
- List only the skills that were loaded in the session, not ones recalled
  from memory. In Claude Code, `scripts/skills-used-trailer.py <session.jsonl>`
  prints the line from the session transcript.
- The trailer goes in the body, so the subject check above is unchanged.

## Quick self-check

```bash
python3 -c "
import re, sys
regex = re.compile(r'^(feat|fix|docs|style|refactor|test|chore|ci|perf|build|revert)(\(.+\))?: .{1,72}\$')
subject = sys.argv[1]
print(len(subject), bool(regex.match(subject)))
" "type(scope): your subject here"
```

If it prints `False`, shorten the description (or fix the type) before
committing — don't push and let CI catch it after the fact.

## If a commit was already pushed with a bad subject

The message must be reworded and the branch force-pushed — there's no way to
fix a commit's message without rewriting its hash. Reuse the exact tree
(`git commit-tree <original-tree> -p <parent> -F <new-message-file>`) so the
code diff is provably unchanged, verify the new subject against the regex
above, then force-push with `--force-with-lease`.
