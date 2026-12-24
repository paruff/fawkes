# Plan: Backstage sign-in through Dex or GitHub, in an image we build (#3463)

| | |
|---|---|
| Issue | #3463 (epic #3229; AC-BETA-01 portal half, unblocks #2629 and #2354) |
| Primary milestone | 0.5 Self-serve delivery |
| Track | `cluster`, access `staging` (= `fawkes-dev-aks`) |
| Planned by | Claude Code, Sonnet 5.5, with read access to `fawkes-dev-aks` and Backstage v1.55.2 source |
| ready-for-build | **yes** for tasks 1, 3 and 3b; task 4 adds a workflow and task 5 an Application, so each asks first |
| Sign-off | @paruff: spec approved 2026-12-22 (chat); this plan awaits merge of its PR |

## Objective

An allowed `uFawkes` developer signs in to `https://backstage.platform.ufawkes.dev` through Dex or GitHub and sees
the catalog and the three golden-path templates; everyone else is refused; the image running is one we built, signed and scanned.

## Tasks

Each is one PR, under 400 lines and at most 5 files; task 3's scaffold, in its own repo, was the exception. Test first
for every task (`AGENTS.md` §2).

| # | Task | Effort | Executor | Depends on |
|---|---|---|---|---|
| 0 | Owner approves the spec; Q1, Q2 and Q4 answered in `spec.md`, Q3 settled by a live login in task 3 | S | owner | — |
| 1 | ADR: Backstage offers Argo CD's Dex and GitHub sign-in, and the app lives in `uFawkes/fawkes-backstage` ([ADR-047](../../adr/ADR-047-backstage-sign-in-and-app-repo.md), Proposed). **Changed 2026-12-24:** the owner chose both buttons, not Dex alone | S | Claude Code Opus | 0 |
| 2 | Dex static client for Backstage in `infra/azure-argocd/values-aks.yaml`, redirect URI `https://backstage.platform.ufawkes.dev/api/auth/oidc/handler/frame`; the client secret and a new `AUTH_SESSION_SECRET` stored in OpenBao and read through an ExternalSecret. Failing render test first. `infra/` needs a second human reviewer | M | Claude Code Sonnet (security) | 1 |
| 3 | The Backstage app in `uFawkes/fawkes-backstage`: a frontend module replacing the sign-in page with a Dex (OIDC) provider, the backend OIDC auth module, Python and MkDocs. Pinned upstream release (1.58.0). Unit test: the rendered sign-in page lists the Dex provider and not `guest`. **Merged 2026-12-24** (fawkes-backstage PRs 1 and 2) | L | Claude Code Sonnet | 1 |
| 3b | In `uFawkes/fawkes-backstage`: add the GitHub button beside Dex, the backend GitHub auth module, and a resolver that admits only members of the `developers` or `approvers` teams who have a `User` entity. Unit tests first: both buttons show and `guest` doesn't; a person outside both teams is refused; both routes give the same user | M | Claude Code Sonnet (security) | 1, 3 |
| 4 | Build workflow in `uFawkes/fawkes-backstage` on a `backstage-image-v*` tag: build for amd64, `trivy` (HIGH and CRITICAL, `--ignore-unfixed`), cosign sign with the pipeline's key format (`--new-bundle-format=false`), push by digest. That repo needs a token that can push to `ghcr.io/paruff/`, and the signing key. **Adds a workflow: ask first** | M | Claude Code Sonnet | 3 |
| 5 | `backstage-application.yaml`: add `auth.providers.oidc` with the Dex `metadataUrl` and the resolver chosen for Q3, point the image at `ghcr.io/paruff/fawkes-backstage@sha256:...`. Keep the GitHub provider, on task 3b's resolver; if 3b isn't in the image yet, leave the GitHub provider out until it is. **Edits an Argo CD Application: owner approval** | M | Claude Code Sonnet | 2, 4 |
| 6 | Live walk-through (AC1 to AC5), on each button: allowed developer in, outsider refused, same Backstage user both ways. Then anonymous 401, and a non-maintainer scaffolds one service. Evidence on #3463, #2629 and #3229 | S | Claude Code Sonnet with owner and a non-maintainer | 3b, 5 |

Order of risk: task 5 changes what runs in front of a public URL. Merge it only after tasks 2 and 4 are live and the signed
image passes Kyverno admission (spec Q4).

## Acceptance criteria

See [`spec.md`](spec.md): AC1 to AC7. The spec was approved for Dex alone, so D1 and D3 still need the GitHub
button added. This plan checks AC1 to AC3 on each button.

## Verification Strategy

Offline, in CI, before any cluster change:

```bash
uv run pytest tests/unit/test_backstage_sign_in.py tests/unit/test_backstage_values.py -q
(cd ../fawkes-backstage && yarn test)   # the app's own tests: sign-in page, resolvers
helm template backstage backstage/backstage --version <pinned> -f <values from the Application> | grep -A8 'auth:'
kubectl kustomize infra/azure-argocd   # or the module's render test for the Dex static client
```

- Red first for each task: the values test fails while `auth.providers.github` is the only provider; task 3b's tests
  fail while the page offers only Dex and while the GitHub route admits someone outside both teams.
- The image build, scan and cosign steps run in the tag workflow in `uFawkes/fawkes-backstage`; link that run on #3463.

On `fawkes-dev-aks` after task 5 syncs (evidence on #3463, #2629, #3229):

```bash
kubectl --context fawkes-dev-aks -n fawkes get pod -l app.kubernetes.io/name=backstage -o jsonpath='{.items[*].spec.containers[0].image}'
curl -s -o /dev/null -w '%{http_code}\n' https://backstage.platform.ufawkes.dev/api/catalog/entities   # 401
```

Plus screenshots of AC1 (the sign-in page), AC2 (catalog and templates) and AC3 (outsider refused), and the first
PipelineRun of the scaffolded service (AC5). A merged PR is not evidence.

## Risks

| Risk | Mitigation |
| --- | --- |
| A Dex change breaks Argo CD sign-in (its only way in; `admin.enabled: "false"`) | Add a static client only; keep the GitHub connector untouched; the values test asserts the connector is unchanged; recovery is a values edit through CI |
| Our own Backstage app is a maintenance burden (upgrades, advisories) | Pin one upstream release; Dependabot or a version-currency row (`docs/ai-sdlc/version-currency/inventory.md`); scan in the build |
| The GitHub button lets in someone outside the two teams: Backstage's GitHub provider has no team setting, and Dex's team filter doesn't cover this route | Task 3b's resolver checks team membership; the button stays off in a deployed Backstage until it does (ADR-047); the live walk-through tries an outsider on each button |
| OIDC claim does not match a `User` entity, so allowed people are refused | Q3 answered with evidence before task 5; the live walk-through tests a real account |
| The new image fails Kyverno (unsigned) and the rollout sticks, as `beta-check` did on 2026-12-22 | Sign in task 4 with the same flags; check admission with a dry run before task 5. `verify-golden-path-images` matches only the `staging` and `prod` namespaces, and Backstage runs in `fawkes`, so check the signature by hand too |
| Backstage stays unreachable for people until task 6 | It is already so today; no data leaks (anonymous API 401) |

## Factory spec block

- **Spec.** Objective, tasks and `spec.md` above. Scenario: a developer opens Backstage, signs in with Dex or GitHub,
  scaffolds a service. Out of scope: other portal features, Argo CD and Grafana sign-in.
- **Acceptance criteria.** AC1 to AC7 in `spec.md`.
- **Queue entry.** Tasks 1, 3, 3b: Project #7 "Ready for agent" once the owner approves. Task 0: "Needs human", Gate "Owner action".
  Tasks 4 and 5: "Needs human", Gate "PR review" (workflow and Application edits).
- **Worker constraint.** One PR per task, each under 400 lines and at most 5 files.
- **Automated checks.** Unit tests, render checks, pre-commit, pr-size, commit-lint, the image build's trivy gate.
- **Merge gate.** Human reviewer (@paruff); security and `infra/` changes; no self-merge.
- **Out-of-scope guard.** No `kubectl apply` by hand, no secrets in git, no `latest` tags, no `--no-verify`, no changes to
  Argo CD's GitHub connector.
