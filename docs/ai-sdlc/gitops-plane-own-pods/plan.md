# GitOps plane counts only the Rollout's pods (#2952)

`check_pods_ready` selected `app=python-fawkes-path`. Tekton copies a PipelineRun's labels onto
its pods, so a PipelineRun labelled that way made the check report 2/12 although both service
pods were Ready.

## Change

Select `app=python-fawkes-path,rollouts-pod-template-hash` in
`scripts/validate-golden-path-gitops.sh`. Only Rollout pods carry the hash label. A Rollout pod
that is not Ready, or no Rollout pods, still fail. The script now runs `main` only when executed,
so the bats test can source it. The other seven checks are unchanged.

## Verification Strategy

`bats tests/bats/unit/test_gitops_plane_pods.bats` with a `kubectl` stub that answers by
selector: 2 Ready Rollout pods plus pipeline pods pass; 1 Rollout pod not Ready fails; no
Rollout pods fails. It failed on `main` first (the old selector counted the pipeline pods).
