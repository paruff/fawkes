# Plan: Beta for a first adopter, then scale

**Traces to:** [`intent.md`](intent.md) → [`spec.md`](spec.md) | **Epics:** #3228 (0.4), #3229 (0.5), #1805 (0.6)
| **Status:** the owner approved this plan's spec on 2026-11-27. Status lives
on [Project #7](https://github.com/users/paruff/projects/7), not here.

Beta is one outcome: AC-BETA-01 to AC-BETA-07 pass, with evidence, six weeks
after approval (by **2027-01-08**). The work is seven goals, each a `goal`
issue that holds its own steps, limits and exit criteria. Goal 2 (scale)
begins with its own spec once Beta closes.

## Goals

| # | Goal | Issue | Criteria | Route | Priority |
| --- | --- | --- | --- | --- | --- |
| 0 | Board reset: this plan merged, issue verdicts recorded, path-to-Beta re-scoped | #2298 | — | Claude Code, Opus | P0 |
| 1 | Alpha ships: #1797, one clean `python-fawkes-path` run (#1858) | #1804 | AC-BETA-06 | Claude Code, Sonnet | P0 |
| 2 | Every DORA panel shows a series Fawkes produces | #2314, #3168 | AC-BETA-05 | Claude Code, Sonnet; sub-issues to opencode | P1 |
| 3 | Python, Java and JavaScript pass `golden-path-verification` on AKS | #2352 (Python, Java), #2992 (JavaScript) | AC-BETA-02 | Claude Code, Sonnet | P0 |
| 4 | A cluster built from tagged releases through CI-gated apply | #2353 | AC-BETA-03 | Claude Code, Opus then Sonnet | P1 |
| 5 | Backstage live with the golden-path templates | #2354 | AC-BETA-01 (portal) | Claude Code, Sonnet | P1 |
| 6 | Single sign-on with GitHub identities and an approver role | #2190 | AC-BETA-04 | Claude Code, Opus (security) | P1 |
| 7 | A non-maintainer ships to production; docs describe Beta as built | #2355 | AC-BETA-01, AC-BETA-07 | Claude Code, Opus | P0 |
| — | Scale: write the Goal 2 spec and plan | #2356 | Goal 2 | Claude Code, Opus | P2 |

## Sequence

```text
week        1          2          3          4          5          6
G0 reset    ██
G1 Alpha    ██████████
G2 DORA     ████████████████████
G3 paths    ░░░░░░░░░░██████████████████████          (░ = no-cluster steps only)
G4 infra    ████████████████████████████████
G5 portal              ████████████████████
G6 SSO                 ██████████████████████
G7 adopter                                  ████████████████████
```

| Goal | Depends on | Why |
| --- | --- | --- |
| G1 | — | Alpha's open items are Beta's prerequisites (spec, Prerequisites) |
| G3 cluster steps | G1 | Don't change `python-fawkes-path`'s Application while #1858's evidence run is pending |
| G5 | #1797 in G1 | Backstage's secrets are placeholders until then |
| G6 | G5 | Backstage must run before anyone can sign in to it |
| G7 | G2–G6 | It is the end-to-end proof of all of them |
| #2356 | G7 | Goal 2 is specified from what Beta teaches |

**Python, Java and JavaScript all gate Beta** (spec C10, changed by the owner
on 2026-12-11).

## Risks

| Risk | Mitigation |
| --- | --- |
| Weeks 4–5 fall over the December holidays | G7 can use a non-maintainer on the Fawkes cluster (AC-BETA-01). Any slip is reported on #2355, and the date is never quietly moved |
| The AKS cluster is destroyed nightly and rebuilt by hand | G4 step 4 replaces the hand rebuild with a CI-built verification cluster. Until then, live steps note the cluster's build time |
| Six goals in parallel for one maintainer's reviews | Small PRs (≤400 lines). Agents take only issues that have files, a reference and exit criteria (`AGENTS.md` §11) |
| A new language takes longer than its Python twin | Node.js starts from an existing template and copies Java's path, which already reaches staging |
| Pressure to mark things done without live proof | Every exit criterion names a run or a paste (`AGENTS.md` §9) |

## Existing issues

Each open issue at `0904e2a9` has one verdict. G0 (#2298) posts each verdict
as a comment that links here. The owner approves every close before it
happens; #2004 was approved as decision C12.

| Verdict | Issues |
| --- | --- |
| **Close: accepted risk** (C12) | #2004 |
| **Close: superseded** (owner to approve) | #1153 (duplicate of #1569); #1680 (DevLake, replaced by ADR-038) |
| **Close when this plan merges** | #2191 (the path to Beta is now defined); #2298 once its comments are posted |
| **Resolved, not verified** | #2081 (built in PR #2144; its rules are missing from the live map, G2); #2079 (`dora:change_failure_rate:ratio30d` exists; verify in G2, then close); #1661 (verify with #1858's run, G1) |
| **Beta, G1** | #1804, #1808, #1797, #1858, #2188, #2325 (BDD tests read a deleted workflow) |
| **Beta, G2** | #2314, #2310, #2312, #2344, #2130, #1572, #1919, #1946, #1948 |
| **Beta, G3** | #2299 (guard only), #2300, #2302, #2120, #2323, #2322 (canary aborts healthy rollouts), #1856, #1909, #2032, #2992 |
| **Beta, G4** | #2126, #1938 |
| **Beta, G5** | #1950 |
| **Beta, G6** | #2190 |
| **Goal 2 (scale)** | #1806, #2124, #1857, #2189, #1942, #1943, #1569, #1578, #1592, #1156, #1735, #1737 |
| **Beside Beta, not gating it** | #2116, #2299 (monolith scaffolds), #2301, #2303, #2304, #2311, #2296, #2227, #2326, #1715, #1792, #1795, #1796, #1949, #1496 |
| **Host hardware, unrelated to the adopter** | #2351, #1922 |

Issues filed since `0904e2a9`, reviewed at `c0973c48` on 2026-11-28:

| Verdict | Issues |
| --- | --- |
| **Beta, G4** | #2411 and #2412 (ignite builds a cluster that converges with no hand step); #2438 (runbook for a cluster that does not converge) |
| **Beta, G2** | #2439 (the nightly golden-path verification is green with no cluster; move it to the LAN cluster); #2440 (`promtool` tests for the DORA rules and alerts) |
| **Beta, G6** | #2437 (platform UIs open only behind HTTPS and GitHub sign-in, TLS on the webhook, no committed passwords); #2629 (Backstage, after #2190 and a patched image) |
| **Goal 2 (scale)** | #2413 (EKS) |
| **Closed into #2976** (post-Beta) | #2414 (GCP; the owner approved the close on 2026-12-11) |
| **Own plan, not gating Beta** | [version-currency](../version-currency/plan.md) (#2366, #2375 to #2394, #2398); #2397 (CI); #2368; #2415; #2370 |

### Outside roadmap suggestions (2026-11-28)

A roadmap that someone outside the project suggested was checked against this
plan. Only #2437 and #2438 were new. The rest are already covered or are
declined:

| Suggestion | Where it is, or why not |
| --- | --- |
| One golden path, commit to production | G3 (#2352) and G7 (#2355) |
| Getting Started tutorial | The install runbook in G4 (#2353), with [`docs/tutorials/1-deploy-first-service.md`](../../tutorials/1-deploy-first-service.md) |
| Contributing guide, `good first issue` | `CONTRIBUTING.md` exists. Goals label `good first issue` sub-issues as they split them (Harnesses and models, below) |
| Case study with DORA deltas | G7: the adopter's own account on #2355, with G2's DORA panels |
| SLOs, incident runbooks, automated rollback | Goal 2 (#2356, #2124, #1943); canary rollback is #2322 in G3 |
| Defer AWS and GCP | #2413 is Goal 2 and is not closed without the owner's approval. #2414 is closed into #2976, with that approval |
| Quarantine `.agents/skills/` | Declined: these files are agent tooling, not part of the product |
| Recruit co-maintainers | Not agent work. The owner decides after G7 |

### Where each check runs

Each environment proves only what a cheaper one cannot. The same plane scripts
(`docs/golden-path-verification-planes.md`) run in each, so a result means the
same thing everywhere. #2368 sets the rule: local before commit, cloud before
merge.

| Environment | Proves | Issues |
| --- | --- | --- |
| Local Docker | Unit and bats tests, rendered manifests, policy tests, and the values of the alert and DORA rules (synthetic series) | #2440 |
| LAN k3s (arm64 and x86) | Argo CD convergence from Git, Tekton, canary and rollback, and the scheduled plane scripts, which give a golden-path success rate | #2351, #2368, #2439 |
| Azure test (rebuilt) | `ignite` from empty, load balancers, TLS, no UI without a sign-in, registry access, SSO, cost, and the adopter's run | #2411, #2412, #2437, #2355 |

From the second outside roadmap: the golden-path success rate is recorded as
data, with no target yet. Targets, chaos drills and SLOs are Goal 2
(#2124, #1942, #1943), and drills run on the LAN cluster. Time to first success is an
exit criterion of #2355. Gremlin and a breakdown by workflow are declined:
Chaos Mesh is already in `platform/apps/`, and those workflows don't exist.

## Order of work from 2026-12-01

Reviewed at `577c8ab0`. This section sets order and route only; status is on
the board. It orders by what Beta needs. The
[version-currency plan](../version-currency/plan.md) still says which upgrades
are security work.

**Where things stand (day 5 of 42).** G0 is closed. G1 needs one clean #1858
run. G2 (#2314) waits for owner review; `dora-metrics` was in CrashLoopBackOff
on AKS on 2026-11-30. G3 to G6 have not started. Five upgrades are merged but
not yet checked on AKS: #1735, #2383, #2384, #2387, #2389. The review findings
of 2026-11-30 are #2518 to #2523.

**One AKS rebuild clears the live checks.** The cluster is stopped on the old
node sizes, and the new ones apply only to a new cluster
([`infra/azure/README.md`](../../../infra/azure/README.md)). Rebuild it once and
use that session for the five upgrades above, #2412 (converges with no hand
step) and the UI sign-in check in #2437. The owner runs the destroy.

### P0: Beta's critical path

| Issue | Why now | Route |
| --- | --- | --- |
| #1858, then #1804 and #1808 | Closes G1; G3's cluster steps wait for it | `claude-code` (Sonnet) |
| #2314 | G2; its sub-issues follow the review | Owner review, then `claude-code` |
| #2412 | The rebuild above; G3 to G7 need a cluster | `claude-code` (Opus plans; owner destroys) |
| #2992 | JavaScript, the last language for AC-BETA-02. The owner creates its two repos first | `claude-code` (Sonnet) |
| #2519 | The adopter's first service from the portal gets no vulnerability scan | `claude-code` |

### P1: the rest of Beta, in parallel

| Issue | Why | Route |
| --- | --- | --- |
| #2353, #2126 | G4 | `claude-code` (Opus, then Sonnet) |
| #2354, #2375 | G5; close #2375 with G5's check | `claude-code` (Sonnet) |
| #2190, #2437, #2629 | G6, security | `claude-code` (Opus) |
| #2518 | A silent empty secret (AC-BETA-06) | `claude-code` |
| #2376, #2381 | ingress-nginx is retired; #2437's TLS needs cert-manager | `claude-code` (Sonnet) |
| #2385 | Kaniko is archived and builds every golden-path image | `claude-code` for the build task; the CI tool pins split off to `opencode,model:nemotron-3-ultra` |
| #2439 | The nightly verification is green with no cluster | `claude-code` |
| #2440 | G2's rule tests | `opencode,model:nemotron-3-ultra` |
| #2522 | Must be true before #2355 closes | `opencode,model:glm-5.3-flash`, after the owner answers the issue |

### P2: beside Beta, mostly opencode

| Issue | Why | Route |
| --- | --- | --- |
| #2388 | Argo Rollouts runs Beta's canary; needs a live canary check | `claude-code` (Sonnet) |
| #2386, #2398 | Renovate; workflow changes need the owner (`AGENTS.md` §6) | `claude-code` |
| #2520 | Before Kyverno is enabled or #2302 starts | `claude-code` |
| #2379, #2393 | Base images and Fawkes' own `latest` tags; the version guard checks them | `opencode,model:nemotron-3-ultra` |
| #2370 | Health checks fail under SQLAlchemy 2 | `opencode,model:nemotron-3-ultra` |
| #2391, #2392 | DevLake is decommissioned (ADR-038) and the extensions are not deployed: the owner picks delete or upgrade first | `opencode,model:nemotron-3-ultra` |
| #2394 | Unversioned installs; under `infra/`, so not the free tier | `opencode,model:glm-5.3-flash` |
| #2521 | With #2376 | `opencode,model:glm-5.3-flash` |
| #2523 | Before any PostgreSQL 17 cluster syncs | `opencode,model:glm-5.3-flash` |
| #2227, #2296 | Already "Ready for agent". #2227's directories can be split into `good first issue`s | `opencode,model:nemotron-3-ultra`; the splits `opencode,model:mimo-v2.6-flash` |

### P3: Goal 2 and later

| Area | Issues |
| --- | --- |
| Goal 2 spec | #2356 (Opus, after #2355) |
| EKS and AWS | #2413, #2377, the EKS part of #2378 |
| Secrets | #2380 (OpenBao, ADR-037; Opus) |
| Operations | #2124, #1942, #1943 |
| Scale | #2189, #1737 |
| Beside Beta | #2116, #2301, #2303, #1715 |
| More clouds, git hosts and registries | #2976 |

**Load.** Claude Code has about 17 of these issues and opencode about 12. Owner
reviews are the limit, not agent time: opencode issues wait in "Ready for
agent" so that Claude Code time goes to the critical path.

## Harnesses and models

As in the spec's table. In practice:

- `goal` issues and anything touching security, RBAC, secrets or `infra/`:
  Claude Code. Opus plans and reviews, Sonnet implements.
- Sub-issues that a goal splits off with files, a reference and exit criteria:
  `opencode,model:nemotron-3-ultra` for multi-file work,
  `opencode,model:glm-5.3-flash` for single-file work.
- `good first issue` for outside contributors: `opencode,model:mimo-v2.6-flash`
  on the free tier.

## Exit criteria

- [ ] #2355 closed, with AC-BETA-01 to AC-BETA-07 each linking its evidence
- [ ] #3228, #3229 and #1805 closed
- [ ] #2356 picked up with the adopter's transaction numbers

## Verification Strategy

How each Beta goal is verified, with the evidence that closes it. Each goal's issue holds the
exact commands in its VERIFY block.

| Goal | Verified by |
| --- | --- |
| 1 (#2953) | Two scheduled `golden-path-verification` runs in a row on `main` pass (`gh run list --event schedule`) |
| 3 (#2352) | A Python and a Java service each reach staging: PipelineRun Succeeded, ArgoCD app Synced and Healthy |
| 3 (#2992) | A Node.js service reaches staging the same way. Built in steps: the shared pipeline takes `nodejs` as a `language` (test, lint and `npm audit --audit-level=high` on the skeleton's pinned Node image, a Node-aware Sonar scan; `tests/unit/test_pipeline_nodejs.py`), then the EventListener trigger and admission-policy values (`tests/unit/test_eventlistener_languages.py`), then the ArgoCD config (`platform/apps/golden-paths/nodejs-fawkes-path/config.yaml`, owner approval, `tests/unit/test_golden_paths_applicationset.py`) and its Backstage catalog location (`tests/unit/test_backstage_plane_token.py`), then the first PipelineRun |
| 4 (#2353) | A tagged release builds a cluster through CI-gated apply; a failed apply raises an alert. Pinning: the bootstrap ApplicationSets take one `fawkesRevision` value (ADR-044; `tests/unit/test_release_pinning.py`), checked on k3s-lan before merge; `release-verify.yml` repeats the pinning tests and the bootstrap build on every `vX.Y.Z` tag (`tests/unit/test_release_verify_workflow.py`); the adopter's Terraform roots (`infra/terraform/modules/azure/examples/adopter/`) pass `terraform init` and `validate` against this tree's modules (`FAWKES_TF_VALIDATE=1 pytest tests/unit/test_adopter_terraform_example.py`); after each release, `FAWKES_TF_VALIDATE=tag` runs the same against the tagged modules. They pin `v0.3.167`, the first release that can build them; `FAWKES_TF_VALIDATE=tag` passes against it. CI plans a root only when something that feeds it changes, so examples and docs under `modules/` plan nothing (`tests/unit/test_terraform_apply_root_selection.py`), and the `infra/azure` plan reads its required `backup_alert_email` from the `BACKUP_ALERT_EMAIL` secret (`tests/unit/test_terraform_apply_workflow.py`); step 4's `verify-release-cluster.yml` (dispatch from main only) builds the adopter roots at a tag inside `fawkes-verify-rg`, waits for every application Synced and Healthy, and destroys with the owner's group removed from state first (`tests/unit/test_verify_release_cluster_workflow.py`); the adopter example's `azurerm` pin must equal the one the release's modules pin, or `terraform init` finds no version (run 51045799197; `tests/unit/test_adopter_terraform_example.py`); the resource-group module accepts `spaincentral`, where `fawkes-verify-rg` lives (run 51049209181; `tests/unit/test_resource_group_regions.py`); the verification run sizes the user pool from the `user_pool_nodes` input (default 1) because spaincentral allows 10 vCPUs and the example's 3 nodes need 16 (run 51052940985; `tests/unit/test_verify_release_cluster_workflow.py`); the destroy steps log in to Azure again first, because the login assertion lasts 5 minutes and the access token an hour (run 51058867665 died on AADSTS700024 an hour in; `tests/unit/test_verify_release_cluster_workflow.py`); the run takes the group name and region as inputs, confined to `fawkes-verify*`, so it can build where there is vCPU quota (spaincentral allows 10 and Azure will not raise it by API; run 51052940985; `tests/unit/test_verify_release_cluster_workflow.py`); a `destroy-only` mode skips the build and destroys what a failed run left behind, clearing its stale state lease first, and the destroy steps carry the client, tenant and subscription ids so the providers and the state backend use OIDC and not the az CLI, whose 5-minute assertion expired 31 minutes into the destroy (run 51082349382; `tests/unit/test_verify_release_cluster_workflow.py`); the cluster destroy drops the node pools from state first, because deleting a pool drains it and a PodDisruptionBudget (kyverno's) blocked the drain for 30 minutes (run 51108982722; `tests/unit/test_verify_release_cluster_workflow.py`); when the health check fails, a read-only step prints why each unhealthy application is so (its conditions, unhealthy resources, node capacity, warning events, pod logs and unbound volumes) before the destroy, because run 8 ended with 16 applications unhealthy and no reason in the log (`tests/unit/test_verify_release_cluster_workflow.py`); `scripts/verify-run-status.sh <run-id>` reads a run's unfinished steps, the leftovers in `fawkes-verify-rg` and both state leases in one call (`tests/unit/test_verify_run_status_script.py`); the run itself is linked on #2353 |
| B0a (#3057) | Canary deploys stay out of DORA (option A, owner decision 2026-12-14): the `dora:*` rules subtract `fawkes_canary_*` series, shown by promtool cases where a canary changes neither `dora:deployment_frequency:rate30d` nor `dora:lead_time_hours:p50_30d` (`promtool test rules tests/prometheus/dora_rules_test.yml`, run on both `dora.yml` and the live copy in `prometheus-application.yaml`); the nightly run emits the series in step 4 |
| 5 (#2354) | A service scaffolded from Backstage reaches staging (PipelineRun and ArgoCD sync linked), and `scripts/validate-golden-path-devportal.sh` passes in CI. Scaffold check service: `paruff/beta-check-fawkes-path` |
| 6 (#2190) | The non-maintainer developer signs in and can promote to staging but not to production. Built in steps: the Argo CD module takes `extra_values_files` (`tests/unit/test_argocd_module_overrides.py`), then the AKS root `infra/azure-argocd` (Azure state, host, TLS, Dex GitHub connector, RBAC; `tests/unit/test_azure_argocd_root.py`), then CI wiring and a one-off state import (owner decision 2026-12-11, option 1 on #2190), then the first apply through CI-gated apply (the AKS API only allows the owner's LAN address, so the AKS plan and apply jobs run on the self-hosted runner `nas`, on pushes to main only; `tests/unit/test_terraform_apply_workflow.py`; the first plan on `nas` must show an in-place update, never a create), (the first AKS plan, #3049, showed the built-in admin login still on; `values-aks.yaml` now turns it off: `tests/unit/test_azure_argocd_root.py`), (a comment-only change under `infra/azure-argocd` starts the first AKS plan after the Node-wrapper fix, #3049), (the AKS plan can be started by `workflow_dispatch` on main, exposes its `Plan:` line and `to_add` as job outputs, and fails when it would add resources unless `vars.AKS_ALLOW_ADD` is true for a first install; a rejected approval no longer raises the failed-apply alert: `tests/unit/test_terraform_apply_workflow.py`), (the self-hosted jobs install Terraform without setup-terraform's Node wrapper, since the runner image has no node: `tests/unit/test_terraform_apply_workflow.py`), (the `openbao` ClusterSecretStore must allow the `argocd` namespace, pinned by `tests/unit/test_openbao_secrets.py`), then Grafana and Backstage |
| 7 (#2355) | A non-maintainer ships to production on the adopter stand-in (`uFawkes/prei`), with the run linked |
