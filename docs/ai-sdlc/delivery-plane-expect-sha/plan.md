# Plan: the delivery plane checks one commit with --expect-sha (#3057, step 2)

Design: [nightly-canary/design.md](../nightly-canary/design.md). The pipeline and gitops planes are one
delivery plane: the commit is built by one and rolled out as seen by the other. Both gain `--expect-sha`.

- `scripts/lib/expect-sha.sh`: `normalize_expect_sha` accepts 7 to 40 hex characters and returns the first 7,
  lower-case (the pipeline's image tag and `image-tag` result). Anything else makes the plane exit 2 before it
  touches the cluster.
- Pipeline plane: with the option, the run under test is the newest run whose `image-tag` result starts with the
  SHA, however old. If none exists the check fails with "No PipelineRun built <sha>; latest run '<name>' built
  '<sha>'". Its task and GHCR checks then run for that run. Without the option nothing changes.
- GitOps plane: two added checks. `Expected SHA in Git`: the tag at the gitops repo's HEAD starts with the SHA, so
  the bump landed. `Expected SHA Live`: the live Rollout image carries it, so Argo CD rolled it out. The existing
  "live matches git" check is kept.
- `validate-golden-path-pipeline.sh` runs `main` only when executed (own commit), so the test can source it.

Security and DORA planes are step 3.

## Verification Strategy

```bash
bats tests/bats/unit/test_delivery_plane_expect_sha.bats tests/bats/unit/test_gitops_plane_pods.bats
shellcheck -x scripts/validate-golden-path-pipeline.sh scripts/validate-golden-path-gitops.sh scripts/lib/expect-sha.sh
scripts/validate-golden-path-pipeline.sh --expect-sha zzz; echo "exit $?"   # 2
```

- Red first, as the history shows: the test commit fails 6 of 9 (the other three already held); the commit after
  it makes all 9 pass.
- `kubectl` and `gh` are stubs reading data from the test's temp dir; nothing touches a cluster.
- Not covered: a live run. That is step 4's canary.
