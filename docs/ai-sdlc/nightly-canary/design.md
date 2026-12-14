# Design: the nightly verification follows a canary commit (B0a, #3057)

Step 1 of #3057. The pipeline and gitops planes count as one delivery plane. It records the two owner decisions of 2026-12-12, what each plane will assert, and one
problem found while reading the code that the owner must settle before step 4.

## Problem

A nightly `golden-path-verification` run takes about a minute and only reads state that already exists.
The pipeline plane passes on the latest `PipelineRun`, however old it is. The gitops plane compares the live
Rollout image with git HEAD, which stays consistent while nothing new is deployed. If a Tekton or Argo CD
change broke the path, every plane could stay green.

## The run's identity: one commit SHA

The nightly run pushes one canary commit to `paruff/python-fawkes-path` and every plane asserts that commit.
The pipeline names it by its 7-character short SHA (`image-tag` result, image tag, GitHub Deployment `ref`), so
each plane takes `--expect-sha <sha>` (7 to 40 hex characters) and compares the first 7. A bad value is a usage
error (exit 2), not a failed check.

| Plane | Reads today | With `--expect-sha` it also requires |
|---|---|---|
| Delivery (the pipeline and gitops planes) | the latest `PipelineRun`'s `image-tag` result, its tasks and a GHCR tag; the image tag at the gitops repo's HEAD against the live Rollout image | A `PipelineRun` that built that SHA, whichever is latest (no such run fails and names the latest run's SHA), its tasks and GHCR tag checked for that run; the tag at HEAD and the live image both carry the SHA, so the bump landed and Argo CD synced it |
| Security | whether the live image's signature verifies | the live image is the one built from that SHA, so the signature checked is the canary's |
| DORA | that the `dora:*` recording rules have values for the service | a successful GitHub Deployment on the app repo for that SHA (the event `gitops-promote` records), whatever its environment |

The DORA plane asserts the raw deployment event, not the `dora:*` rules. Those rules read
`argocd_app_sync_total` and Tekton's pipeline-duration histogram, and neither carries a commit SHA.

## Decision 2 (owner): the canary is a real commit

It goes through the real webhook trigger, so it exercises build, sign, push, the gitops bump, the Argo CD sync and
the DORA event. It is an empty commit on `main` of `python-fawkes-path`.

- It depends on #3055. The owner chose TLS (option A); the Ingress is in #3071. Step 4 waits for the owner's
  DNS record and webhook URL changes.
- Stop rule: if the pipeline token cannot push to that repo, step 4 stops and names the repo and the permission.

## Decision 1 (owner): canary deploys are left out of DORA metrics

The owner asked for each canary deploy to be marked (label or annotation on the commit, the `PipelineRun` and the
deployment event) and filtered out of every `dora:*` rule, with a promtool test showing a canary does not move
`dora:deployment_frequency:rate30d` or `dora:lead_time_hours:p50_30d`.

**Finding, checked 2026-12-13: a marker alone cannot be filtered.** A PromQL rule can only filter on a metric's
labels, and the two sources have none to spare:

- `argocd_app_sync_total` has `name`, `namespace`, `project`, `dest_server`, `dry_run` and `phase`. A canary sync
  of the real app has the same `name` as any other sync of it.
- `tekton_pipelines_controller_pipelinerun_duration_seconds_bucket` has `pipeline`, `namespace` and `status`.
  Tekton's `metrics.pipelinerun.level` is `pipeline`, so there is no per-run label, and a histogram cannot have one
  run subtracted from a quantile.

The marker can still go on the commit, the `PipelineRun` and the GitHub Deployment (`environment: canary`), which is
what lets the DORA plane and humans tell a canary apart. Excluding it from the Prometheus rules needs one of:

| Option | What changes | Cost |
|---|---|---|
| A. Count and subtract | The nightly run sends a `fawkes_canary_*` counter through the OTel collector (it already has `prometheusremotewrite`); the `dora:*` rules subtract it | Lead time is a quantile, so it needs the canary's own duration emitted as well |
| B. Separate identity | The canary builds under its own `Pipeline` or deploys as its own Argo CD `Application`, so the label differs | It stops being the real path, which is the point of the canary |
| C. Take the deployment signal from GitHub Deployments | `dora:*` read deployments by `environment`, so `canary` falls out | Replaces the data source of the rules; the largest change |

**Chosen by the owner, 2026-12-14: option A.** The rules subtract `fawkes_canary_argocd_syncs_total{name,phase}` and
`fawkes_canary_pipelinerun_duration_seconds_bucket{status,pipeline,le}` (shaped like the series they travel through; see
`dora:canary_syncs:increase30d` and `dora:pipelinerun_duration_bucket:increase30d` in `dora.yml`, tested in
`tests/prometheus/dora_rules_test.yml`). The nightly run in step 4 must emit them. Known gap: `dora:change_incident:by_app`
reads Argo CD's raw 70-minute sync counter, so a canary sync can briefly mark an incident as change-caused.

The options were left open when this note was written: the owner or the design review picks one before step 4, because the workflow and the
pipeline's marking step depend on it. **Gap in the issue:** none of its five steps covers marking the
`PipelineRun`, the exclusion in `dora.yml` or its promtool test. Add a step between 3 and 4 for them.

## Steps, and how they will be built

1. This note.
2. A failing bats test, then `--expect-sha` in the delivery plane (pipeline and gitops). A pull request whose only content is a red test
   cannot merge, so the test and the minimal implementation that turns it green go in one PR, test commit first.
3. `--expect-sha` in the security and DORA planes, one test each, red first.
4. The workflow creates the canary, waits on each stage with explicit deadlines (at most 20 minutes) and passes the SHA
   to every plane. Needs the marking decision above and #3055's cutover.
5. Docs and the README badge.

Existing plane scripts stay; no second verification system. The workflow must not depend on AKS: it runs on
`[self-hosted, fawkes-lan]` with a kubeconfig secret, so the same job can later run against k3s-lan.
