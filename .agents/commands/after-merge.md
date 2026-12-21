---
description: "After a PR merges: confirm it, update main, run preflight, report the verdict"
argument-hint: "<pr number>"
---
Follow up on the merge of PR `$ARGUMENTS`. Read-only against clusters; the only write is a
fast-forward of your local `main`.

1. `gh pr view $ARGUMENTS --json state,mergedAt,mergeCommit,title`. If `state` isn't `MERGED`, say
   so and stop; don't wait or poll.
2. `git fetch origin main`, then on `main` with a clean tree `git merge --ff-only origin/main`.
   If the tree is dirty or the merge isn't a fast-forward, report it and stop. Never reset, stash
   or force anything.
3. Run `make preflight FOR=test CLUSTER=all`. Quote the verdict line and every FAIL line with its
   fix; don't run a fix. Fixes that change a cluster wait for the user's go-ahead.
4. Report: PR title and merge commit, the preflight verdict, and what changed since the last run
   if you know it.
