# Plan: sonar-scanner-cli 11.2 to 12.5 in the Tekton pipelines and golden-path templates

Traces to pipeline images #3116, goal #3054 (AC-BETA-06) and epic #1805. The owner approved the #3116 version
bumps on 2026-12-15 (option C) and asked on 2026-12-17 to work through #3116, including this major bump.
`docker.io/sonarsource/sonar-scanner-cli:11.2` had 493 high or critical findings, all with a fixed version, none
critical (scanned on fawkes-dev-aks 2026-12-15, #3116). `12.5` (scanner CLI 8.5.0, pushed 2026-11-23) is the newest
tag on Docker Hub, checked 2026-12-17; it is past ADR-040's 7-day wait.

## What changes between 11.2 and 12.5

From the image's release notes (GitHub releases of SonarSource/sonar-scanner-cli-docker) and the scanner's own
changelog (SonarScanner CLI docs, SonarQube Server 2026.3):

- The image's bundled JRE moves from Java 17 to Java 21 (12.0). The scan runs inside the image, so the services'
  own Java versions do not matter.
- The scanner CLI moves from 7.x to 8.5. Its changelog lists no breaking change in 8.x; the last one was 7.0
  (ISO-8859-1 in properties files dropped), which 11.2 already had.
- 12.1 sets `$HOME` as the scanner user's home directory. The pipeline step already keeps the scanner's working
  directory in `/tmp` because the source is cloned as root (#2617, `tests/unit/test_sonar_scan_can_write.py`), so
  this should not matter; it is the change most likely to show up on AKS.
- Newer images add Python 3.13 and Poetry for SonarQube's SCA, unused here.

Files: the golden-path pipeline and the three golden-path skeleton pipelines. They move together because the pin
guard requires every file that sets `sonar-scanner-cli` to agree. That is five files with this plan, at the
guideline. One image per PR, as #3116 asks.

## Verification Strategy

- `tests/unit/test_version_pins.py::test_versions_are_pinned_and_agree` went red when only
  `platform/apps/tekton/golden-path-pipeline.yaml` moved to 12.5 (the skeletons still said 11.2) and is green with
  all four at 12.5. `tests/unit/test_sonar_scan_can_write.py` stays green.
- Not done before merge: a Trivy scan of `sonar-scanner-cli:12.5` (no scanner in the authoring session), and any
  PipelineRun.
- After merge: Argo CD shows the `tekton` app Synced and Healthy; a `golden-path-verification` run is green for
  python, java and nodejs-fawkes-path, with the sonar-scan step passing its quality gate in each; and
  `scripts/aks-image-findings.sh` shows `sonar-scanner-cli:12.5` with no fixable high or critical finding, or the
  leftovers go on `docs/reference/accepted-image-findings.md` (#3214). If the sonar step fails on AKS, that is the
  behaviour change #3116's STOP_RULES split into its own issue.
