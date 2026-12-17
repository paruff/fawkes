# AC-BETA evidence tracker

One row for each acceptance criterion in [spec.md](spec.md). A criterion is **Passed** only when its
evidence is linked on its own issue: a CI run, a Tekton PipelineRun, an Argo CD sync, or a Grafana
screenshot from a live query. A merged PR is not evidence. `tests/unit/test_ac_beta_evidence_tracker.py`
fails if a row is missing, its title differs from the spec, or a Passed row has no link.

Update the row in the same PR that links the evidence. Last reviewed 2026-12-17.

| ID | Criterion | Status | Evidence | Waiting on |
| --- | --- | --- | --- | --- |
| AC-BETA-01 | Self-serve delivery | Not passed | None yet. Prerequisites: staging and prod namespaces, nightly `golden-path-verification` green against staging, canary rollback proven once (#1805) | A non-maintainer's own run (#2354); Backstage reachable over HTTPS (#2629) |
| AC-BETA-02 | Golden paths | Not passed | Python and Java accepted by the owner on #2352 (2026-12-11). Nightly `golden-path-verification` green on 2026-12-15 to 17 (reported by the cluster session) | Owner chose option C on #2992 and confirmed it for TechDocs on 2026-12-17 (stated in the session): the plane checks the docs source instead of reading TechDocs through Backstage, so TechDocs Viewable stays pending and Pipeline Status has no plugin (#1949). Owner acceptance of JavaScript |
| AC-BETA-03 | Infrastructure from versioned releases | Not passed | None yet | Tagged releases and the empty-subscription runbook (#2353) |
| AC-BETA-04 | Single sign-on | Not passed | None yet. Backstage OAuth and token are stored and synced. Config read on 2026-12-17 (reported by the cluster session): Argo CD uses Dex with the GitHub connector and admin login off; Grafana has GitHub auth on. The owner reported on 2026-12-17 that Grafana GitHub sign-in works (stated in the session, nothing linked yet). No Argo CD sign-in is reported, and no prod GitHub environment exists | GitHub sign-in proven on AKS (#2190, #3052); prod approver role (#3034); Backstage Ingress and a patched image (#2629, #2375) |
| AC-BETA-05 | Real DORA metrics | Not passed | None yet. Rules queried through Prometheus on 2026-12-17 (reported by the cluster session): deployment frequency and change failure rate have data per app; lead time exists only for python-fawkes-path; `dora:rework_rate:ratio` reads 2.67 | Lead time for java and nodejs, the rework rate value, then Grafana screenshots from a live query, attached on #3033. The per-service panels exist and the known-gaps lists in `tests/unit/test_dora_rules_and_dashboards.py` are empty (#2310, #2314) |
| AC-BETA-06 | No known P0 security issues | Not passed | Measured, not passed: `scripts/aks-image-findings.sh` on 2026-12-17 exited 2 (82 images, 3270 high or critical findings; 13 images have critical findings; 2 Weaviate images unscanned by a Docker rate limit). Reported by the cluster session, not yet linked to a run | Image bumps, one draft PR each (#3054, #3126); Backstage via #2629; scanner prints no fixed versions and hits the Docker rate limit |
| AC-BETA-07 | Claims match reality | Not passed | None yet | Last: after the other six |
