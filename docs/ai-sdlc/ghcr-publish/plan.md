# Plan: publish scaffolded images without a manual ghcr visibility step (#2601)

> **Fable is unavailable and excluded.** No step assumes it. Planned under Goal 2 (#3253).

| | |
|---|---|
| Issue | #2601 (AC-BETA-01) |
| Primary milestone | 0.5 Self-serve delivery |
| Secondary milestones | 0.8 Live status (#2976 registry support builds on the choice) |
| Milestone flag | `milestone-forward`, blocked by 0.4 Golden paths you can trust |
| Track | `duet`. No cluster access needed: GitHub Actions or Tekton credentials change; no cluster command (Goal 1). |
| Track escalation | **Partial mismatch, raised on #2601.** "A fresh scaffold passes `scan-image` and deploys" is a live run. That proof joins #2599's Cluster sub-issue. |
| Planned by | Claude Code, Opus 5.5: decomposition, drafting, format check and approval recommendation |
| ready-for-factory | **no**: the owner picks option 1 or 2 |
| ready-for-build | **no**: same |
| Sign-off | @paruff: pending |

## Objective

A new ghcr package pushed by the golden-path pipeline is scannable by `scan-image` (Trivy) and pullable by staging and prod, with no one changing package settings. Today a package pushed with a personal token is private and unlinked; there is no API to change visibility, and the `org.opencontainers.image.source` label does not link it (PR #2592, closed).

## Decision for the owner (options inline)

1. **Build in GitHub Actions with `GITHUB_TOKEN`.** The package inherits the public repo's visibility. Cost: a second build system next to Tekton; DORA spans and signing must move or be duplicated; the scaffolded repo needs a workflow.
2. **Keep Tekton; give `scan-image` registry credentials and the namespaces an `imagePullSecret`.** Credentials come from OpenBao through External Secrets (`platform/apps/openbao-secrets/`). Cost: one more managed secret per namespace; packages stay private.

**Recommendation: 2.** It keeps one pipeline (the `language` parameter design), keeps the Tekton DORA spans, and is the same shape ACR, ECR and GAR need later (#2976). Private packages are also the safer default for adopters.

## Tasks (written for option 2; option 1 replaces 2 to 4)

| # | Task | Effort | Executor | Depends on |
|---|---|---|---|---|
| 1 | Owner picks option 1 or 2 on #2601 | S | owner | — |
| 2 | Failing test: `golden-path-pipeline.yaml`'s `scan-image` task mounts a docker-config secret; then add it | M | Claude Sonnet (Duet) | 1 |
| 3 | ExternalSecret for a read-only `ghcr-pull` secret in `staging` and `prod`; failing render test first | M | Claude Sonnet (Duet) | 1 |
| 4 | Golden-path gitops skeletons reference `imagePullSecrets` (overlay, not base) | S | Claude Sonnet (Duet) | 3 |
| 5 | `scripts/put-secret.sh` instructions for the owner to store the read-only token | S | Claude Haiku (Duet) | 3 |
| 6 | Proof joins #2599's Cluster sub-issue | — | Claude Code Sonnet (Cluster, staging) | 2 to 5 |

## Acceptance criteria

1. `scan-image` reads registry credentials from a mounted secret. Test: a unit test over the rendered Tekton task.
2. `staging` and `prod` each get a `ghcr-pull` Secret from OpenBao. Test: `kustomize build` (offline render) of `platform/apps/openbao-secrets/` shows both ExternalSecrets.
3. Overlays set `imagePullSecrets`; base does not. Test: render test over the gitops skeleton.
4. (Cluster sub-issue) A fresh scaffold passes `scan-image` and deploys with the package left private.

## Verification Strategy

Criteria 1 to 3: unit tests and offline renders, dry run. Criterion 4 is the Cluster sub-issue's.

Task 2 (2026-12-19): `scan-image` binds the pipeline's optional `dockerconfig` workspace and sets
`DOCKER_CONFIG` for its Trivy step, as `sign-and-sbom` already does. Test:
`test_the_scan_reads_registry_credentials_like_the_sbom_step` in
`tests/unit/test_pipeline_signs_and_sboms.py`, red before the change and green after; `kustomize build
platform/apps/tekton` renders both. The `templates/*-service/skeleton/tekton-pipeline.yaml` copies are
left alone: the golden path builds with `golden-path-pipeline.yaml`.

Task 4 (2026-12-19): the python-service gitops skeleton (#2599 task 2) gets `imagePullSecrets: ghcr-pull`
on its ServiceAccount from `overlays/beta` and `overlays/prod`, not from base. Test: the render test in
`tests/unit/test_python_template_creates_gitops_repo.py`, red before (KeyError), green after. The
`ghcr-pull` Secret itself is task 3, which waits on how each environment's store gets its OpenBao role.

Task 3, part 1 (2026-12-20, owner's 2601 option B): `openbao-staging` and `openbao-prod` ClusterSecretStores, each
limited to its namespace, log in as their own OpenBao role (`external-secrets-staging`, `-prod`) whose policy reads only
`secret/staging/*` or `secret/prod/*`, not all of `secret/`. The roles are created by OpenBao's self-init, which runs
on a fresh OpenBao only, so on the running cluster the two stores report not ready until it is rebuilt. Part 2 adds
the `ghcr-pull` ExternalSecrets and, as the stopgap the owner chose, lets them use the existing `openbao` store until
then. Test: `test_each_environment_has_a_store_limited_to_its_namespace` and
`test_openbao_creates_a_role_per_environment_that_reads_only_its_path` in `tests/unit/test_openbao_secrets.py`, red
before (2 failed), green after. Not verified: the self-init HCL on a live OpenBao.

Task 3, part 2, and task 5 (2026-12-20): a `ghcr-pull` ExternalSecret (type `kubernetes.io/dockerconfigjson`) in
`staging` and in `prod`, read from `staging/ghcr-pull` and `prod/ghcr-pull`. As the stopgap, they use the shared
`openbao` store, whose namespaces now include `staging` and `prod`; once the running OpenBao has the per-environment
roles, they switch to `openbao-<env>` and the shared store drops both namespaces. `docs/MULTI_PROVIDER_SETUP.md` gives
the `put-secret.sh` commands for a read-only token. Test: `test_each_environment_gets_a_ghcr_pull_secret_for_private_images`,
`test_every_stored_secret_has_an_external_secret` and `test_every_hand_provided_secret_is_documented`, red before
(4 failed), green after (9 passed); removing the stopgap namespaces fails `test_only_the_platform_namespaces_may_use_the_store`.
`kubectl kustomize platform/apps/openbao-secrets` renders both. Not verified: that `staging` and `prod` exist before
`openbao-secrets` syncs on a fresh cluster.

Task 3, part 3 (2026-12-26, #3463): the same `ghcr-pull` ExternalSecret in `fawkes`, read from `fawkes/ghcr-pull`, so
Backstage can pull its private image. Test: `test_fawkes_pulls_the_private_backstage_image_with_its_own_read_only_secret`,
red before (3 failed in the file), green after. The owner stores the token on each cluster before the merge; until it is
stored, the ExternalSecret reports `SecretSyncedError` and `openbao-secrets` shows Degraded.

## Factory spec block

- **Spec.** Objective, decision and tasks above. Scenario: a new service's first image is private, and the pipeline scans it and staging pulls it anyway. Out of scope: registries other than ghcr (#2976), GitHub App work (#2600).
- **Acceptance criteria.** 1 to 3 here; 4 in the Cluster sub-issue.
- **Queue entry.** Project #7 "Needs human", Gate "Decision"; then "Ready for agent", label `claude-code`, P1.
- **Worker constraint.** One PR per task, each under 400 lines.
- **Automated checks.** pre-commit (including the K8s secret scan), unit tests, artifact-chain, pr-size, commit-lint. A worker could commit a token to make the test pass; the secret-scan hooks and the reviewer stop it.
- **Merge gate.** Human reviewer (@paruff); security review because it touches credentials; no self-merge; never auto-merge.
- **Out-of-scope guard.** No secret values in Git; no `.github/workflows/` (option 1 would need owner approval for that); no Argo CD `Application` edits; no agent settings.

Task 3, part 3 (2026-12-21): on AKS, whose OpenBao started on 2026-12-01, `openbao-staging` and `openbao-prod` stay
`InvalidProviderConfig` ("unable to create client") and hold the whole `openbao-secrets` app Degraded (#3428), though no
ExternalSecret uses them. Adding the roles to a running OpenBao needs `roles-admin` (#2529), which exists only after a
fresh start, so `apply-openbao-roles.py` fails at login there. The two stores move to
`platform/apps/openbao-secrets/environment-stores.yaml`, which the kustomization does not list, until that fresh start.
Test: `test_the_app_applies_only_stores_the_running_openbao_can_serve`, red before (extra stores applied), green after;
`test_every_external_secret_uses_a_store_the_app_applies` guards the stopgap. Not verified: the app going Healthy on AKS.

Task 3, part 3, note for the fresh start (2026-12-21): AKS's `fawkes/cosign-signing-key` in OpenBao has a stray version 2, an
unused cosign key pair created by mistake when a key meant for k3s-lan was written to AKS. Version 3 restores version 1's
data (public-key fingerprint `0012f22c`), which AKS's Secret and pipeline use. Version 2 (`96a752e0`) is used nowhere; k3s-lan
has its own key (`590cc942`). It could not be destroyed on the running OpenBao: `secrets-writer` has no `secret/destroy/*`
capability and no root token or `roles-admin` exists (ADR-037). The fresh start that adds `roles-admin` and the per-environment
roles wipes OpenBao, which removes it; no separate step is needed. After that start, re-store the cosign key with
`put-secret.sh` against the intended cluster only (check the target first; a write once went to the wrong cluster).
