# Plan: a check after each Tekton sync (#3223)

Item 1 of #3223. Traces to #3116 and the outage that #3222 fixed.

On 2026-12-17, #3218 gave Tekton a shell image that runs as root. The vendored release sets
`set-security-context: "true"`, so every TaskRun with a `script:` failed in its `place-scripts` container. Argo CD
still showed the `tekton` app as Synced and Healthy, and the break only showed when someone ran a pipeline by hand.

## Change

`platform/apps/tekton/sync-check.yaml` adds an Argo CD PostSync hook Job, with its own ServiceAccount, a Role
limited to TaskRuns in `fawkes`, and a ConfigMap holding a one-step TaskRun with a script. After each sync the Job
deletes the previous check run, creates a new one and waits up to about 4.5 minutes. If the run fails or does not
finish, the Job fails and Argo CD marks the sync as failed, which its retry policy repeats up to 5 times.

Both the Job and the check step use `alpine/k8s` 1.37.4 by digest, run as user 65532 with no added capabilities.

## Verification Strategy

- `tests/unit/test_tekton_sync_check.py` checks that the file is in the kustomization, that the Job is a PostSync
  hook that fails once and is replaced on the next sync, that it runs as non-root with the pinned image, that the
  check run uses a script step, that the script exits 1 on a failed run, and that the Role only touches TaskRuns.
  All six fail on main and pass on this branch.
- Not verified yet: that `alpine/k8s` runs kubectl as user 65532 (it is built to run as root), and the hook on a
  live cluster. After merge: the `tekton` app's last sync shows the `tekton-sync-check` Job as Succeeded, and
  `kubectl get taskrun -n fawkes -l app.kubernetes.io/part-of=tekton-sync-check` shows one Succeeded run.
- To prove it catches the fault, reapply #3218's patch on a test cluster and see the sync fail.

## How to revert

Revert the PR. Argo CD prunes the ServiceAccount, Role, RoleBinding and ConfigMap; delete any leftover
`tekton-sync-check` Job and TaskRun by hand.
