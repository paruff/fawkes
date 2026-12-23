# AC-BETA evidence tracker

One row for each acceptance criterion in [spec.md](spec.md). A criterion is **Passed** only when its
evidence is linked on its own issue: a CI run, a Tekton PipelineRun, an Argo CD sync, or a Grafana
screenshot from a live query. A merged PR is not evidence. `tests/unit/test_ac_beta_evidence_tracker.py`
fails if a row is missing, its title differs from the spec, or a Passed row has no link.

Update the row in the same PR that links the evidence. Last reviewed 2026-12-23.

| ID | Criterion | Status | Evidence | Waiting on |
| --- | --- | --- | --- | --- |
| AC-BETA-01 | Self-serve delivery | Not passed | None yet. Prerequisites: staging and prod namespaces, nightly `golden-path-verification` green against staging, canary rollback proven once (#1805) | A non-maintainer's own run (#2354); Backstage reachable over HTTPS (#2629) |
| AC-BETA-02 | Golden paths | Not passed | Python and Java accepted by the owner on #2352 (2026-12-11). JavaScript: nightly `golden-path-verification` green for all three languages on [2026-12-19](https://github.com/uFawkes/fawkes/actions/runs/50435056516), [2026-12-20](https://github.com/uFawkes/fawkes/actions/runs/50573342314), [2026-12-22](https://github.com/uFawkes/fawkes/actions/runs/50959215758) and [2026-12-23](https://github.com/uFawkes/fawkes/actions/runs/51233576136); red on 2026-12-21 (#2992, closed 2026-12-21) | Owner decision on #2992: are these nightlies enough for the JavaScript path? |
| AC-BETA-03 | Infrastructure from versioned releases | Not passed | None yet | Tagged releases and the empty-subscription runbook (#2353) |
| AC-BETA-04 | Single sign-on | Not passed | Argo CD and Grafana: a second user signs in with GitHub, sees staging, and is refused a prod sync ([2026-12-22](https://github.com/uFawkes/fawkes/issues/3052#issuecomment-7946531926)); `validate-at-beta-04-sso.sh` 16 of 16 ([2026-12-19](https://github.com/uFawkes/fawkes/issues/3052#issuecomment-7875498617)). Backstage: none yet | Owner acceptance of the Argo CD and Grafana evidence (#3052); prod approver role (#3034); Backstage sign-in over HTTPS and a patched image (#2629, #3463, #2375) |
| AC-BETA-05 | Real DORA metrics | Not passed | None yet. Change failure rate recording rules are live | Per-service dashboard view; empty known-gaps list in the drift test (#2310, #2314); screenshots attached (#3033) |
| AC-BETA-06 | No known P0 security issues | Not passed | Unsigned images: rejected in staging and prod, policy in Enforce ([2026-12-21](https://github.com/uFawkes/fawkes/issues/3228#issuecomment-7930551614)). Kaniko: gone from the golden-path build ([2026-12-19](https://github.com/uFawkes/fawkes/issues/3220#issuecomment-7875505973)). Findings: the golden-path images have only accepted ones ([2026-12-21](https://github.com/uFawkes/fawkes/issues/3228#issuecomment-7929654594)); the rest of the fleet has not passed | The "bump:" issues #3117 to #3126, each finding fixed or accepted, then a dated re-measure of the whole fleet. Found by the script on 2026-12-23 and not accepted: CVE-2026-124747 (busybox, `alpine/git:v2.56.1` as rebuilt 2026-12-20), CVE-2026-118028 (critical, Tomcat 11.0.27, Java golden path, fixed in 11.0.29), CVE-2026-127109 (promzard) and GHSA-8r27-mm5g-38ww (blakesmith/ar), both Node.js golden path with no fix yet |
| AC-BETA-07 | Claims match reality | Not passed | None yet | Last: after the other six |
