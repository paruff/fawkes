# Plan: name the missing onboarding grants before the first pipeline run (#2981)

Onboarding a scaffolded service failed three times inside a PipelineRun: the Tekton PAT had no
access to the gitops repo, the ghcr package was private, and `main` required a review the trigger
could not give itself. Each showed up only after a run started.

`scripts/golden-path-preflight.sh <app-repo> <gitops-repo>` now names all of it up front. One line
per check, `PASS`, `FAIL` or `UNKNOWN`, with the place to fix it:

| Check | How | Fails when |
| --- | --- | --- |
| `token-app`, `token-gitops` | `GET /repos/<repo>/pulls` and `/contents` with the cluster's token | Any answer but 200 |
| `image-public` | Anonymous `ghcr.io/token` pull token, then `GET /v2/<app>/tags/list` | Any answer but 200 |
| `webhook` | `gh api repos/<app>/hooks` | No active `push` hook ending in `/tekton-webhook` |
| `merge-rules` | `gh api repos/<app>/rules/branches/main` | Never; it reports whether a review is required |

Exit 0 when all pass, 1 when one fails, 2 when none fails but one is `UNKNOWN` (no cluster, no `gh`
login). The token is read once from Secret `fawkes/tekton-gitops-github-token` and handed to `curl`
through `--config -`, so it is never an argument and never printed. The token checks prove read
access only and say so in their own output. The script is read-only throughout.

`gh` does its own `--jq` filtering, so the script needs no `jq`. The bats stub answers with the
already-filtered value, which means the test covers the decision, not the filter expression.

## Verification Strategy

```bash
bats tests/bats/unit/test_golden_path_preflight.bats
pre-commit run shellcheck --files scripts/golden-path-preflight.sh
```

- Red first: the bats file with the script absent → all five tests fail with code 127
  (`Command not found`).
- With the first draft of the script: tests 1–4 failed on their own assertions; the spacing in
  `%-7s` output (`PASS    token-app`) did not match a single-space glob. The assertions now match
  each status and name with `grep -qE '^PASS +token-app '`.
- After the fix: `1..5`, all `ok` — every grant in place (exit 0, no token in the output or in any
  recorded argument), a 403 on the gitops token (exit 1, `FAIL token-gitops`), a private package
  (exit 1), no webhook (exit 1), an unreachable cluster (exit 2, two `UNKNOWN` lines).
- The bats file stubs `kubectl`, `gh` and `curl`; no cluster, Secret or real API was reached.
  shellcheck and shfmt (pre-commit's pinned hooks) pass.
