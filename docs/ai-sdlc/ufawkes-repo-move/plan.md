# Plan: name the golden-path repositories under uFawkes

The owner moved `python-`, `java-`, `nodejs-` and `beta-check-fawkes-path` and their `-gitops` repositories from `paruff`
to the `uFawkes` org on 2026-12-22. GitHub redirects git and API reads from the old names, so Argo CD kept syncing and the
nightly verification stayed green (AKS smoke 39 of 40, golden path verification green at 13:23 UTC). Two things broke:

- A webhook now reports `uFawkes/<repo>`, and the Tekton EventListener only matched `paruff/<repo>`, so a push no longer
  starts a PipelineRun.
- The Python template opened its onboarding PR against `paruff/fawkes`.

## Change

- Tekton (EventListener filters, fixed parameters, the admission policy on PipelineRuns, the pipeline and preview task),
  Argo CD sources (`platform/apps/golden-paths/*/config.yaml`, the Python ApplicationSets), Backstage catalog locations,
  templates, `catalog/platform-status.yaml`, `scripts/lib/golden-path-service.sh` defaults, the plane scripts and the
  member journeys name the repositories under `uFawkes`.
- Images stay at `ghcr.io/paruff/<name>`: packages don't move with a repository, the push token and the Kyverno image
  pattern (`ghcr.io/paruff/*`) cover that path, and a registry path can't hold `uFawkes` (no uppercase). A scaffolded
  service's image is now `ghcr.io/paruff/<repository name>`, not `ghcr.io/<owner>/<name>`.

Edits Argo CD manifests (`AGENTS.md` §6): the owner asked for this PR on 2026-12-22.

## Verification Strategy

- `pytest tests/unit/test_golden_path_repos_owner.py`: failed on main (stale `paruff/<repo>` names and triggers), passes
  now. The full unit suite (1469) and BATS unit suite (303) pass.
- After merge and Argo CD sync: a push to `uFawkes/python-fawkes-path` starts a PipelineRun
  (`kubectl -n fawkes get pipelineruns --sort-by=.metadata.creationTimestamp | tail -1`), and the next nightly
  golden path verification stays green.

## Progress

- 22 Dec 2026: the AppProjects `golden-paths-staging` and `golden-paths-prod` still listed `paruff/*-fawkes-path-gitops.git`
  as their only source, so after the move Argo CD refused the new `uFawkes` repoURLs and all 8 golden-path Applications on
  AKS showed sync and health Unknown (gated AKS smoke, run 51085276125). They now list `uFawkes`.
  `test_each_projects_sources_permit_every_golden_path_repo` fails on main and passes with the change.
- 22 Dec 2026: the "Verify signature" step in `reusable-image-signing.yml` still matched a certificate identity starting
  `https://github.com/paruff/fawkes/`, and `validate-golden-path-security.sh` and `validate-golden-path-dora.sh` defaulted
  to `paruff/...`. The signing workflow now matches `ufawkes/fawkes` case-insensitively (the owner's case in the
  certificate is unconfirmed: no run has reached signing since the move) and both scripts default to `uFawkes/...`.
  `test_every_golden_path_repository_is_named_under_ufawkes` now covers the workflow and the `:-paruff/...` shell
  defaults; it failed on those three lines and passes now. Not done until a service run on main shows "Verify signature"
  green: the first post-move run (51119035762) failed earlier, at "Build and push" (`permission_denied: The requested
  installation does not exist` pushing to `ghcr.io/paruff/...`), so the packages need to grant `uFawkes/fawkes` access.
- 23 Dec 2026: the plan said "the push token covers `ghcr.io/paruff/*`". It does not: a `uFawkes/fawkes` run's
  `GITHUB_TOKEN` cannot write to packages owned by the `paruff` user, so every service build failed at "Build and push"
  (`permission_denied: The requested installation does not exist`, run 51119035762). The reusable service workflow now
  takes an optional `ghcr-push-token` secret (the build login and the signing job use it as user `paruff`, falling back
  to `GITHUB_TOKEN`), and the six service workflows pass the repository secret `GHCR_PUSH_2PARUFF_TOKEN`.
  `tests/unit/test_ghcr_push_token.py` failed on all four checks before the change and passes now. Done when a service
  run on main passes "Build and push" and "Verify signature".
