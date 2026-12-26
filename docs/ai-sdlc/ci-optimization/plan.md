# CI optimization plan

For #2397. Evidence: [`baseline.md`](baseline.md) and
[`mapping.md`](mapping.md). Every change under `.github/workflows/` needs the
maintainer's approval first (`AGENTS.md` §6), and so does the `AGENTS.md` edit
in item 5.

## Changes, ranked

Savings are estimates in runner minutes per 30 days, from the baseline.

| # | Change | Saves | Risk |
|--:|---|--:|---|
| 1 | On PRs and pushes to main, run Terraform Checks only when a `*.tf` file, `infra/**`, `.tflint.hcl` or the workflow changes; also nightly. [#3677](https://github.com/uFawkes/fawkes/issues/3677) reverses the earlier "always on main" | ~350 on PRs, plus ~1,900 on main (#3677's estimate) | Low. The nightly run catches faults no path shows; Merge gate stops a red PR |
| 2 | ~~CodeQL: drop `java-kotlin` and `ruby`~~ **Not doing** (maintainer, 2026-11-28): the `java-service` template skeleton ships to new services, and the minutes are free and parallel | 0 | – |
| 3 | IDP E2E on PRs only when what it deploys changes; schedule daily, not every 6 h | ~650 | Medium. The path list must be complete; push to main stays unfiltered as the net |
| 4 | Service tests: only changed services (all when `common` or the workflow changes); drop the per-service Ruff steps | ~80 | Low. Main runs all |
| 5 | Pin uFawkesPipe `v2.0.1` by SHA in four workflow calls and the hook `rev`; fix `AGENTS.md` and `docs/PR_STANDARD.md` | 0 | Low (see the mapping) |
| 6 | Remove the DORA wrapper jobs around policy enforcement; keep those around the CI guard until [uFawkesPipe#329](https://github.com/paruff/uFawkesPipe/issues/329) | ~5 | Low |
| 7 | Delete `reusable-policy.yml` | 0 | None found: no caller |
| 8 | Delete `security-plane-adoption.yml` and correct `docs/security-plane/` | 0 | Approved. Three service templates and `docs/security-plane/` point at it and need a replacement |
| 9 | Make `smart-alerting-ci.yml` call the Python golden path | 0 | Low. Needs a `platforms` input: the golden path builds `arm64` with no QEMU step |
| 10 | Delete `golden-path-acceptance-tests.yml` as part of #2439 | 0 | Do it with #2439, not before |
| 11 | Python Service Coverage only when `services/**` or another file its tests read changes, on PRs and main (#3677) | up to ~1,100 per 14 days, as #3677 estimates | Medium. Merge gate passes a skipped job, so `tests/unit/test_service_coverage_filter.py` checks the path list. Verify as items 1, 3 and 4 |

Items 1, 3 and 4 save about 1,100 of 5,389 minutes (20%). Median PR feedback is
set by the slowest check, now the security job, E2E, CodeQL and Code Quality
at 2 to 5 minutes each; items 1 and 3 take the security job and E2E off most PRs; CodeQL and Code Quality still run.

Not planned: merging the two gitleaks and Trivy runs. Moving the uFawkesPipe
scan onto every PR would cost more minutes than it saves until
[uFawkesPipe#323](https://github.com/paruff/uFawkesPipe/issues/323) lets one
call replace both.

## When each check runs

| Event | Runs |
|---|---|
| Pull request | Required checks, commit and size gates, and anything whose paths changed |
| Push to main | The PR checks without the path filters of items 1, 3 and 4. PR-only gates (artifact chain, commit lint, PR size, Main CI Gate) do not run |
| Schedule | E2E daily; golden-path verification daily; CodeQL weekly; accessibility daily as now |

## Upstream

[#322](https://github.com/paruff/uFawkesPipe/issues/322) (defect),
[#323](https://github.com/paruff/uFawkesPipe/issues/323),
[#324](https://github.com/paruff/uFawkesPipe/issues/324),
[#325](https://github.com/paruff/uFawkesPipe/issues/325),
[#326](https://github.com/paruff/uFawkesPipe/issues/326),
[#327](https://github.com/paruff/uFawkesPipe/issues/327),
[#329](https://github.com/paruff/uFawkesPipe/issues/329).

## Verification Strategy

One small PR per item.

- **Items 1, 3, 4 (a check runs less often):** on a throwaway branch, seed a
  fault in a filtered path (invalid HCL, a broken manifest that E2E applies, a
  failing service test) and link the red run in the PR. Then show an unrelated
  change skipping the step while the check still reports.
- **Items 4, 7, 8 (something is removed):** for Ruff, seed a lint fault in a
  service and link the red Code Quality run. For the deletions, link the search
  that shows no caller.
- **Item 8:** the deleted jobs only echoed, so nothing needs a seeded fault.
  `scripts/validate-security-plane.sh` no longer expects the file.
- **Item 6:** link a run whose log still shows `job-start` and `job-finish`
  from the called workflow.

- **Item 9:** the caller's paths do not include workflow files, so a throwaway PR that touches the service shows Test passing, and the next service change on main shows it building `amd64`, scanning and signing.
- **Item 10:** link a nightly verification run that runs all four scripts
  against a cluster.
- **Item 5:** the PR's own runs call the new SHA; Main CI Gate and the security
  scan pass.
- **Required checks:** neither name changes, so the ruleset stays as it is.
- **After:** two weeks after the last merge, measure again the same way and add
  the before and after figures to the baseline.
