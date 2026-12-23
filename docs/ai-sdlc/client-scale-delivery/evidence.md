# AC-BETA evidence tracker

One row for each acceptance criterion in [spec.md](spec.md). A criterion is **Passed** only when its
evidence is linked on its own issue: a CI run, a Tekton PipelineRun, an Argo CD sync, or a Grafana
screenshot from a live query. A merged PR is not evidence. `tests/unit/test_ac_beta_evidence_tracker.py`
fails if a row is missing, its title differs from the spec, or a Passed row has no link.

Update the row in the same PR that links the evidence. Last reviewed 2026-12-22.

| ID | Criterion | Status | Evidence | Waiting on |
| --- | --- | --- | --- | --- |
| AC-BETA-01 | Self-serve delivery | Not passed | None yet. Prerequisites: staging and prod namespaces, nightly `golden-path-verification` green against staging, canary rollback proven once (#1805) | A non-maintainer's own run (#2354); Backstage reachable over HTTPS (#2629) |
| AC-BETA-02 | Golden paths | Not passed | Python and Java accepted by the owner on #2352 (2026-12-11). JavaScript: nightly `golden-path-verification` green on 2026-12-19 and 2026-12-20 (#2992, closed 2026-12-21) | Owner decision on #2992: are two green nightlies enough for the JavaScript path? |
| AC-BETA-03 | Infrastructure from versioned releases | Not passed | None yet | Tagged releases and the empty-subscription runbook (#2353) |
| AC-BETA-04 | Single sign-on | Not passed | None yet. Backstage OAuth and token are stored and synced | GitHub sign-in proven on AKS (#2190, #3052); prod approver role (#3034); Backstage Ingress and a patched image (#2629, #2375) |
| AC-BETA-05 | Real DORA metrics | Not passed | None yet. Change failure rate recording rules are live | Per-service dashboard view; empty known-gaps list in the drift test (#2310, #2314); screenshots attached (#3033) |
| AC-BETA-06 | No known P0 security issues | Not passed | None yet | The "bump:" issues #3117 to #3126 (#3054 closed 2026-12-17 with the fleet still far from zero), then a re-measure of the fleet |
| AC-BETA-07 | Claims match reality | Not passed | None yet | Last: after the other six |
