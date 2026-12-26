# Plan: fawkes-on-fawkes DORA metrics follow the repo to uFawkes/fawkes (#3726)

## Problem

The repo moved from `paruff/fawkes` to `uFawkes/fawkes`. GitHub's PR search doesn't follow the rename: under the
old name it returns an empty list, not an error. `dora-metrics` recorded that as a successful refresh with 0
deployments, and the fawkes-on-fawkes panels showed 0 deployments per day and no lead time.

## Change

One PR, more than 5 files (owner's approval on #3726, 25 and 26 Dec 2026), because the service and the rules must
change together: changing only the service would empty both panels.

- `services/dora-metrics`: the default repo is `uFawkes/fawkes`, and before each search the GitHub collector asks
  the REST API for the repo's `full_name`, which does follow a rename. A different name fails the refresh, so it
  shows as a failed refresh, never as 0 deployments.
- `platform/apps/dora-metrics/deployment.yaml`: `DORA_METRICS_REPO` is `uFawkes/fawkes`.
- `platform/apps/prometheus/rules/dora.yml` and its copy in `prometheus-application.yaml`: the `repo` selector.
- `tests/prometheus/dora_rules_test.yml` and the names on the DORA dashboard.

Not changed: the `ghcr.io/paruff/...` image names, which are a registry path, and the Argo CD `repoURL`s.

## Verification Strategy

- Unit, red first: `services/dora-metrics/tests/test_main.py::test_a_renamed_repo_fails_the_refresh_instead_of_reporting_zero`
  and `test_github_collector_query.py::test_a_repo_github_reports_under_another_name_fails_before_any_search`
  fail on the old code and pass now.
- `promtool test rules tests/prometheus/dora_rules_test.yml` passes with the new name. The old test file against
  the new rules fails, so the rules and the test can't drift apart unnoticed.
- Live, after the sync (not done yet, unverified): on AKS both `dora:fawkes_repo_*` rules return a value above 0 for
  `repo="uFawkes/fawkes"`. Also not checked: whether the token in `fawkes/dora-metrics-github-token` can read
  `uFawkes/fawkes` (`scripts/token-whoami.sh` shows that without printing it). If it can't, the refresh fails
  visibly, which the counter `fawkes_repo_dora_refresh_failures_total` shows.
