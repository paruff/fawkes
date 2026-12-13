# Plan: the security and DORA planes check one commit with --expect-sha (#3057, step 3)

Design: [nightly-canary/design.md](../nightly-canary/design.md). Step 2 did the delivery plane
([plan](../delivery-plane-expect-sha/plan.md)); this adds the same option to the other two planes that need it.
It reuses `scripts/lib/expect-sha.sh`, so a malformed SHA exits 2 in all four scripts.

- Security plane: with the option, the live Rollout image's tag must start with the SHA before `cosign verify` runs.
  A different image fails the check, names both tags, and cosign is not run, so the signature checked is always the
  canary's.
- DORA plane: new `Deployment Event` check, run only with the option. It lists GitHub Deployments on the app repo
  (`APP_REPO`, default `paruff/python-fawkes-path`) whose `ref` is the SHA and passes when one has a newest status of
  `success`, whatever its environment. The `dora:*` rules are checked as before; they carry no commit, so they cannot
  tie the run to a commit.
- `validate-golden-path-dora.sh` runs `main` only when executed (own commit); the security plane already did.

## Verification Strategy

```bash
bats tests/bats/unit/test_security_dora_expect_sha.bats
shellcheck -x scripts/validate-golden-path-security.sh scripts/validate-golden-path-dora.sh
scripts/validate-golden-path-dora.sh --expect-sha zzz; echo "exit $?"   # 2
```

- Red first: the test commit fails 7 of 9; the next commit passes all 9. That commit also fixes two mistakes in
  the tests themselves (an unexported stub variable and a failing function called without `|| true`). With the
  scripts reverted and the fixed tests kept, 7 fail.
- `kubectl`, `gh` and `cosign` are stubs; nothing touches a cluster or GitHub.
- Not covered: the real deployment `ref` format. The pipeline sets it to its `new-tag` parameter; the test assumes
  that is the short SHA. Step 4's canary run is the first real check.
