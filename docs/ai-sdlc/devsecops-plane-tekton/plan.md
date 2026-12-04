# Plan: devsecops plane validator checks the Tekton pipeline's gates

Traces to paruff/fawkes#2633 and #2636. The validator checked self-hosted
SonarQube, Trivy inside Harbor and Jenkins, none of which is the dev design. The
golden-path pipeline runs SonarCloud with a quality gate, Trivy (CRITICAL/HIGH
fails the build), an SBOM and cosign signing (see `sonar-host-url` in
`platform/apps/tekton/golden-path-pipeline.yaml`: self-hosted SonarQube was
dropped because it never came up on the small dev cluster). The checks now read
those gates from the live Pipeline.

## Verification Strategy

- Red (observed): 15 of 25 failed on `fawkes-dev-aks` (SonarQube, Trivy, Jenkins absent).
- Green (observed): 18/18 pass. Each gate is matched against the live Pipeline JSON
  (quality-gate wait, `--exit-code 1`, `CRITICAL,HIGH`, SBOM, cosign), the scan and
  signing secrets exist, and a PipelineRun has Succeeded through every gate.
- Secrets scanning is verified as a repository gate (gitleaks in pre-commit and CI).
- Removed only checks for components that are intentionally not deployed; every
  security control they stood for has an equivalent check above.
