# Plan: quality-gates BDD scenarios become pytest wiring checks

KL-19 slice 4. `security-quality-gates.feature` (23 scenarios) ran through `quality_gates_steps.py` (613 lines).
Roughly 80% of its steps had empty bodies ("the build log must contain ...", "the pipeline must continue to the
Push Artifact stage"); the rest grepped for a single word anywhere in a file, so most documentation scenarios
passed on `"remedi" in docs`.

Change: `tests/unit/test_quality_gates_wiring.py` (23 tests) parses the Pipeline and checks what enforces the gates:
SonarQube waits for the gate and blocks the build; Trivy fails on CRITICAL,HIGH with exit code 1, scans the built
digest and gates signing; test fixtures are allowlisted by path. Documentation checks are per section, not
file-wide, so a language example must name its own config and coverage report. The feature, steps, and the
`python-bdd-acceptance` step that ran them go; the collect-only step stays to guard the remaining step tree.

Not covered: that a real failing scan fails a real PipelineRun (a cluster test; `make test-live`), the `.trivyignore`
override end to end, Mattermost failure notification, and the DORA "quality-gate" failure tag. The old scenarios
never tested these.

Found, not fixed here: the Java example in the doc still shows a Jenkinsfile and a `harbor.fawkes.local` image;
both were removed from the platform. Separate docs fix.

## Verification Strategy

- 23 pass. Mutating the real files (`--exit-code 1` to 0, `qualitygate.wait=true` to false, Go `coverage.out`
  removed, the DON'T heading renamed) made four tests fail; files restored.
- `pytest -c tests/bdd/pytest.ini tests/bdd/step_definitions/ --collect-only` still succeeds.
