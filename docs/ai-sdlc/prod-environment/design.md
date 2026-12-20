# Design: a production environment that needs an approver (B3, #3053)

Step 1 of #3053. It settles where production runs, how each service gets an Application per
environment, how the promotion to production is raised, and how the approver rule is enforced. It
records the owner decisions of 2026-12-12 and lists what the owner must still settle before step 3.

## Owner decisions (2026-12-12)

- Beta has a production environment: a `prod` namespace on `fawkes-dev-aks`. A separate cluster waits for Goal 2.
- Production promotion is a pull request on the service's `-gitops` repo that a member of `uFawkes/approvers` must approve.
- Staging promotion stays automatic and needs no approver.

## What exists today (checked 2026-12-15)

- `platform/bootstrap/golden-paths-applicationset.yaml` generates one Application per
  `platform/apps/golden-paths/<name>/config.yaml`. It deploys path `.` of the `-gitops` repo into namespace `fawkes`.
- Each `-gitops` repo has `base/` (the Rollout, with the image tag) and `overlays/{alpha,beta,prod}`. The `prod`
  overlay sets namespace `fawkes-python-prod` and a host, and nothing deploys it.
- The `gitops-promote` task (`platform/apps/tekton/golden-path-pipeline.yaml`) edits the image tag in
  `base/deployment.yaml`, opens a PR and merges it with `gh pr merge --admin`. It then records a GitHub Deployment
  with `environment: production`.
- `paruff/python-fawkes-path-gitops` has no branch protection. The org has the teams `approvers` and `developers`.

## The problem to avoid

The image tag lives in `base/`. A prod overlay inherits base, so merging the staging bump would also change what
production runs. Production must pin its own tag, or it deploys without anyone approving.

## Design

### One Application per environment

The ApplicationSet's matrix list gets two elements instead of one, and the template names the Application
`<name>-<env>`:

| env | Application | path | namespace | sync |
|---|---|---|---|---|
| staging | `<svc>-staging` | `overlays/beta` | `staging` | automated, prune, selfHeal |
| prod | `<svc>-prod` | `overlays/prod` | `prod` | automated, prune, selfHeal |

Production syncs automatically because the merge of the approved PR is the approval. There is no second gate in Argo CD.

- The `golden-paths` AppProject adds `staging` and `prod` to `destinations`. `CreateNamespace=false` stays, so the namespace
  comes from a `Namespace` manifest in `platform/` carrying the four required labels.
- `applicationsSync: create-update` stays. The existing `<svc>` Application is therefore not deleted when the new
  names appear, and two Applications would own the same objects in `fawkes`. Step 3 must remove the old
  Application by hand, with the owner's approval, in the same change window.

### Production pins its own image

`overlays/prod/kustomization.yaml` gains an `images:` entry (`name`, `newTag` or `digest`). It overrides the tag in
`base/`, so a staging bump never reaches production. Only a PR that edits `overlays/prod/kustomization.yaml` does.

### How the production PR is raised

After `gitops-promote` has merged the staging bump, a new step opens a PR that sets `images[].newTag` in
`overlays/prod/kustomization.yaml` to the tag staging now runs. It only opens the PR: no `--admin`, no `--auto`, no merge.
The step runs only when the staging bump landed, and applies the same "tip of main" check as the staging step so a
replayed run cannot propose an older tag.

The staging merge also drops `--admin` (below). The PR body names the image digest and links the PipelineRun.

### How the approver rule is enforced

Each `-gitops` repo gets:

- `CODEOWNERS` with `/overlays/prod/ @uFawkes/approvers`.
- A branch ruleset on `main`: pull request required, **0** required approvals, **code owner review required**,
  no bypass actors.

Zero required approvals plus code-owner review means a PR touching only `base/` needs no review (staging stays
automatic) and a PR touching `overlays/prod/` cannot merge without an `approvers` member. The author of a PR cannot
approve it. The Tekton token must not be in `approvers`.

This only works if the token stops using `--admin`: an admin merge bypasses code owner review. Step 4 changes the staging merge to a normal merge.

### DORA events

`gitops-promote` records `environment: production` today, at the staging bump. Once production exists that is wrong
and would inflate deployment frequency. The staging step records `environment: staging`. Production's event is
recorded when the approved PR merges (a workflow in the `-gitops` repo on push to `overlays/prod/**`, or an Argo CD
notification). Which one is open question 3.

## Steps (as in #3053)

1. This note.
2. Failing test: `kustomize build` of each service renders a staging and a prod Application, and `overlays/prod` carries its own image pin.
3. ApplicationSet and AppProject change. **Needs the owner's approval** (`AGENTS.md` §6, Application manifests).
4. Promote step opens the production PR; staging merge drops `--admin`; the staging DORA event is `staging`.
5. CODEOWNERS and ruleset on each `-gitops` repo (the owner applies it if the token cannot).
6. The golden-path template scaffolds the prod overlay pin, CODEOWNERS and the Application pair.

## Decisions (owner, 2026-12-15)

1. **Namespace:** one `prod` namespace for all services, set in each `overlays/prod`.
2. **Staging:** `overlays/beta` in its own namespace, not path `.` in `fawkes`. This moves running services (see below).
3. **Production DORA event:** a workflow in each `-gitops` repo on push to `overlays/prod/**`.
4. **Ruleset bypass:** no bypass actors, including the owner.

### What decision 2 changes

Staging stops being the current single environment. Each `-gitops` repo already has `overlays/beta`
(it sets `fawkes-<svc>-beta` today); this design asks for one shared `staging` namespace, to match `prod`
(open point: the owner said "its own namespace" and has not said whether that is one `staging` namespace or one per
service; one `staging` is assumed here, as for production).

Moving staging out of `fawkes` touches everything that reads the namespace:

- the golden-path Rollouts' analysis queries (the namespace is an argument) and each overlay's Ingress host;
- Tekton's `gitops-promote`, which edits `base/deployment.yaml` and must keep doing so for staging;
- the nightly `golden-path-verification` planes, which look in `fawkes` today (pipeline, gitops, security, DORA,
  progressive delivery), and `scripts/validate-golden-path-*.sh`;
- the `golden-paths` AppProject: it allows only `fawkes` and needs `staging` and `prod`;
- `Namespace` manifests for `staging` and `prod` in `platform/`, with the four required labels, because
  `CreateNamespace=false` stays;
- the old `<svc>` Applications (`applicationsSync: create-update` never deletes them): they own the same
  objects in `fawkes` and must be removed by hand, by the owner, in the same window.

`overlays/prod` also changes: its namespace is `prod`, not `fawkes-<svc>-prod`.

Cut-over order, to keep the services up: create the namespaces; deploy `<svc>-staging` beside the old
Application; check it Healthy; update the verification scripts to the new namespace; remove the old Application.
The nightly run is red between the last two steps, so do them in one sitting.

## Out of scope

A second cluster, progressive analysis on prod beyond what the Rollout already does, and the Production issues
numbered 3029 to 3036 (from the part of #3034 this note takes).
