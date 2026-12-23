# Member journeys

What a member of a delivery team does on Fawkes, written as Gherkin so it reads as the
acceptance criteria it proves, release by release through 1.0 (`docs/ai-sdlc/release-roadmap/plan.md`,
KL-19). Each feature is tagged with its criterion and the release it ships in;
`tests/unit/test_member_journeys.py` keeps the tags and the count honest.

| Release | Feature | Criterion | Runs on |
| ------- | ------- | --------- | ------- |
| 0.4 | [sign_in.feature](sign_in.feature) | AC-BETA-04 | dev clusters nightly; release |
| 0.4 | [golden_paths.feature](golden_paths.feature) | AC-BETA-02 | dev clusters nightly; release |
| 0.4 | [security.feature](security.feature) | AC-BETA-06 | dev clusters nightly; release |
| 0.5 | [self_serve_delivery.feature](self_serve_delivery.feature) | AC-BETA-01 | dev clusters nightly; release |
| 0.5 | [dora_metrics.feature](dora_metrics.feature) | AC-BETA-05 | dev clusters nightly; release |
| 0.6 | [infra_from_releases.feature](infra_from_releases.feature) | AC-BETA-03 | release only (paid resources) |
| 0.7 | [one_front_door.feature](one_front_door.feature) | AC-CP-01 | dev clusters nightly; release |
| 0.7 | [value_stream.feature](value_stream.feature) | AC-CP-05 (draft) | dev clusters nightly; release |
| 0.8 | [live_status.feature](live_status.feature) | AC-CP-02 | dev clusters nightly; release |
| 1.0 | [dora_any_pipeline.feature](dora_any_pipeline.feature) | AC-CP-03 | dev clusters nightly; release |
| 1.0 | [supported_tools.feature](supported_tools.feature) | AC-CP-04 | every PR (repo only) |
| 1.0 | [stability_promise.feature](stability_promise.feature) | AC-1.0-01 | release only (upgrade run) |
| 1.0 | [fills_the_gaps.feature](fills_the_gaps.feature) | AC-1.0-02 (draft) | dev clusters nightly; release |

AC-BETA-07 (docs match reality) is a document audit, not a member journey. AC-CP-05 and
AC-1.0-02 are named by their milestones but not yet defined in the roadmap, so their scenarios are
drafts. Journeys after 1.0 (Software factory, Scale, 1.x) join when their criteria are written.

## Signing in on the dev clusters

"I am signed in as a member of the ... team" uses a **Dex test login** on the LAN k3s and
AKS dev clusters: Dex keeps a few local users with fixed names in the `developers`,
`approvers` and neither group, and the test signs in through the real Dex and Argo CD sign-in
pages, so the roles are exercised the way a person meets them. This is a dev-only exception to
ADR-043 (GitHub is the only identity provider), chosen by the owner on 2026-12-20. The test
users' passwords are generated in the cluster and kept in OpenBao; they are never committed or
printed. Production keeps GitHub only.

## Status

Every feature is tagged `@wip`: the scenarios are the specification, and their steps are bound
one journey at a time (`docs/ai-sdlc/member-journeys/plan.md`). A scenario loses `@wip` only
when every step checks the real cluster.

Bound so far:

- `test_sign_in.py` signs in to Argo CD through Dex's local test login with plain HTTP requests
  (`argocd_dex.py`, no browser) and asks Argo CD's own RBAC whether each user may sync staging and production
  (`argocd account can-i`), so a run changes nothing. It runs only when `FAWKES_ARGOCD_URL` and the
  `FAWKES_DEX_*_PASSWORD` variables are set. Its Grafana steps (`grafana_dex.py`, #3418) sign in through
  Grafana's OAuth and Dex the same way, then check the member's own name, that a developer can read the DORA
  dashboard but Grafana's `meta.canSave` is false, and that someone outside both teams is refused. They run where
  `FAWKES_GRAFANA_URL` is set, and Grafana signs in through Dex only once #3574 is live on AKS. The owner's
  decision on #3418 question 3 (2026-12-23) is AKS only for now: set
  `FAWKES_GRAFANA_URL=https://grafana.platform.ufawkes.dev` there, and leave it unset on k3s-lan, where the steps skip
  with that reason until k3s-lan has a Grafana host with a certificate (#2629). Backstage does not
  sign in through Dex yet (#3463), so its step skips and `sign_in.feature` keeps `@wip`.
- `test_self_serve_delivery.py` uses the journey service, a service scaffolded once from the python-service
  template and used only by this test, so nightly commits stay out of the golden paths and their DORA numbers.
  Each run pushes one marker commit (`.journey/last-run.txt`) and waits for the plane checks
  (`validate-golden-path-<plane>.sh --expect-sha`) to see that commit built, signed and running in staging.
  Scaffolding and promotion to production skip, so the feature keeps `@wip`. Settings: `JOURNEY_SERVICE`,
  `JOURNEY_GITHUB_TOKEN` (push to that repository only), `JOURNEY_TIMEOUT`.
