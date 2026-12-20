# Member journeys

What a member of a delivery team does on Fawkes, written as Gherkin so it reads as the
acceptance criteria it proves (the Beta criteria in `ACCEPTANCE-ASSESSMENT.md`, KL-19).
Each feature is tagged with its criterion; `tests/unit/test_member_journeys.py` keeps the
tags and the count honest.

| Feature | Criterion | Runs on |
| ------- | --------- | ------- |
| [sign_in.feature](sign_in.feature) | AC-BETA-04 | dev clusters nightly; release |
| [self_serve_delivery.feature](self_serve_delivery.feature) | AC-BETA-01 | dev clusters nightly; release |
| [golden_paths.feature](golden_paths.feature) | AC-BETA-02 | dev clusters nightly; release |
| [dora_metrics.feature](dora_metrics.feature) | AC-BETA-05 | dev clusters nightly; release |
| [security.feature](security.feature) | AC-BETA-06 | dev clusters nightly; release |
| [infra_from_releases.feature](infra_from_releases.feature) | AC-BETA-03 | release only (paid resources) |

AC-BETA-07 (docs match reality) is a document audit, not a member journey.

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
