# Plan: member journey acceptance scenarios

Nothing tests what a member does: sign in, scaffold, ship, promote. The member journeys in
`tests/acceptance/member_journeys/` write each member-facing release criterion through 1.0 (owner,
2026-12-20: Beta first, then 0.7, 0.8 and 1.0) as scenarios a person can read, then bind their steps
one journey at a time against the dev clusters. Journeys after 1.0 join when their criteria are written.

Sign-in on the dev clusters uses a Dex test login, a dev-only exception to ADR-043 chosen by the
owner (2026-12-20): local Dex users in the `developers`, `approvers` and neither group, with
passwords generated in-cluster and held in OpenBao. Production keeps GitHub only. Dex is not yet
deployed on the LAN k3s (release gate failures since run #14), so it comes first there.

Order: the specification (this change); Dex with test users on the dev clusters (Argo CD
values, needs owner approval); sign-in steps; golden paths, security and DORA steps (read-only,
reuse `tests/smoke` and `scripts/validate-golden-path-*.sh`); self-serve delivery steps (creates
repositories, so it needs a cleanup rule); a nightly workflow on the LAN runner.

## Verification Strategy

- `pytest tests/unit/test_member_journeys.py`: every feature names one criterion and the release
  it ships in, every member-facing criterion from 0.4 to 1.0 has a journey, scenarios are counted,
  and unbound features stay tagged `@wip`.
- Each later slice removes `@wip` from a feature only with step definitions that pass against
  k3s-lan in the nightly report.
- 2026-12-23, #3418 question 3 (owner, option 1): the Grafana steps of `sign_in` run on AKS only for now. On k3s-lan
  they skip, with that reason, until it has a Grafana host with a certificate (#2629). So `sign_in.feature` can lose
  `@wip` only from an AKS run, not from the k3s-lan nightly report.
- 24 Dec 2026: the owner picked option 1 for #3418 question 4. `.github/workflows/member-journeys-aks.yml` runs `test_sign_in.py` against AKS nightly at 05:00 UTC on the LAN runner, with Argo CD and Grafana URLs set and the Dex test passwords read from the `argocd-dex-test-users` Secret and masked (`tests/unit/test_member_journeys_aks_workflow.py`). Not yet run (unverified): the kubeconfig account needs `get` on that one Secret, and the first run shows whether the Grafana steps pass on AKS.
- 25 Dec 2026: the first run (25 Dec 11:59 UTC) stopped at "Check permissions", as expected (nightly issue #3737). The owner decided on #3416 that the verifier may `get` that one Secret. `docs/runbooks/golden-path-verifier/dex-test-users-rbac.yaml` is a Role in `argocd` with `get` on `argocd-dex-test-users` by name, bound to the verifier (`tests/unit/test_verifier_dex_test_users_rbac.py`). The owner applied it by hand to fawkes-dev-aks on 26 Dec (next entry).
- 26 Dec 2026: the owner applied that Role to fawkes-dev-aks, and a manual run (51928895161) read the passwords. All 7 tests then failed on a 404 from `/applications`: Argo CD serves its UI only to a client that sends `Accept: text/html`, and the sign-in helper did not. `argocd_dex.py` now sends it, and the fake Argo CD in `tests/unit/test_journey_argocd_dex.py` answers 404 without it. The steps after sign-in have not run on AKS yet (unverified).
- 26 Dec 2026: with that fix, a manual run on AKS (51931235088) was green: 5 passed, 2 skipped. The Backstage skip is expected (#3463). The DORA dashboard scenario was skipped by mistake, because "I open {front_door}" also matched its step; that step now matches the three front doors by name (`tests/unit/test_journey_sign_in_steps.py`). With that, a manual run on AKS (51934240307) was green: 6 passed, 1 skipped (Backstage, #3463), so the sign-in journey, the DORA dashboard included, passes on AKS.
- 26 Dec 2026: the owner picked option 1 for #3416 question 1: create the verifier account on k3s-lan and apply the same verifier RBAC files there. On AKS the account was made by hand, with no manifest in Git. `docs/runbooks/golden-path-verifier/serviceaccount.yaml` is the account and its token Secret, and the runbook beside it (`README.md`) applies it and the four RBAC files with `--context k3s-lan` on every command and makes its kubeconfig without printing the token (`tests/unit/test_verifier_serviceaccount.py`). Not yet applied (unverified). The k3s-lan journeys workflow comes later; it needs that kubeconfig as the `LAN_GOLDEN_PATH_KUBECONFIG` secret, Dex with the test users and the `argocd-dex-test-users` Secret on k3s-lan, and k3s-lan's Argo CD URL.
