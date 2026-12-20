# Security Quality Gates Configuration

## Overview

Fawkes platform enforces security quality gates at multiple stages in the CI/CD pipeline to prevent vulnerable code and images from being deployed. This document describes how quality gates are configured, their severity thresholds, and the override processes for legitimate exceptions.

## Quality Gate Types

### 1. SonarQube Quality Gates (SAST)

SonarQube performs Static Application Security Testing (SAST) on source code and enforces quality gates before code can proceed to the build stage.

#### Default Quality Gate Thresholds

| Metric                         | Operator        | Threshold | Impact         |
| ------------------------------ | --------------- | --------- | -------------- |
| New Bugs                       | Is Greater Than | 0         | Pipeline fails |
| New Vulnerabilities            | Is Greater Than | 0         | Pipeline fails |
| New Security Hotspots Reviewed | Is Less Than    | 100%      | Pipeline fails |
| New Code Coverage              | Is Less Than    | 80%       | Pipeline fails |
| New Duplicated Lines (%)       | Is Greater Than | 3%        | Pipeline fails |
| New Maintainability Rating     | Is Worse Than   | A         | Pipeline fails |

#### Configuration in Pipeline

The gates are tasks in `python-fawkes-path-pipeline`
([`platform/apps/tekton/golden-path-pipeline.yaml`](../../../platform/apps/tekton/golden-path-pipeline.yaml)),
so every PipelineRun runs them. A PipelineRun chooses the language and the image, nothing else:

```yaml
apiVersion: tekton.dev/v1
kind: PipelineRun
metadata:
  generateName: my-service-
  namespace: fawkes
spec:
  pipelineRef:
    name: python-fawkes-path-pipeline
  taskRunTemplate:
    serviceAccountName: golden-path-pipeline-sa
  params:
    - name: language
      value: java        # python or java; each has its own lint-and-test task
    - name: repo-url
      value: https://github.com/paruff/my-service.git
    - name: image-name
      value: ghcr.io/paruff/my-service
    - name: app-repo
      value: paruff/my-service
    - name: gitops-repo
      value: paruff/my-service-gitops
```

The two workspaces come from the trigger template: `source` (a 2Gi PVC per run, so two pushes
cannot share a checkout) and `dockerconfig` (Secret `ghcr-push-creds`, with `.dockerconfigjson`
mapped to `config.json`, which is what the Buildpacks build reads).

`secrets-scan` and `sonar-scan` finish before `build-and-push` starts, so a failing gate stops the
run before an image reaches the registry.

#### Customizing SonarQube Quality Gates

To customize the quality gate for a specific project (the pipeline's `sonar-host-url` defaults to
SonarCloud; the self-hosted SonarQube above is reachable through the same `sonar-host-url`):

1. **Access the SonarQube UI**:

   ```bash
   # Local development
   open http://sonarqube.127.0.0.1.nip.io

   # Production
   open https://sonarqube.fawkes.example.com
   ```

2. **Navigate to Quality Gates**:

   - Click **Quality Gates** in the top menu
   - Click **Create** to create a custom gate

3. **Define Conditions**:

   - Add conditions based on your requirements
   - Set thresholds for each metric
   - Save the quality gate

4. **Assign to Project**:
   - Go to your project
   - Click **Project Settings** → **Quality Gate**
   - Select your custom quality gate

#### Override Process for SonarQube

**When to Override**: Use overrides sparingly and only for:

- False positives confirmed by security team
- Known issues with documented mitigation
- Technical debt with approved remediation plan

**How to Override**:

1. **Inline Suppression** (Code-level):

   ```java
   // Java example
   @SuppressWarnings("java:S1234")  // Document reason!
   public void problematicMethod() {
       // Implementation
   }
   ```

   ```python
   # Python example
   def problematic_function():  # noqa: S102 - Reason documented in JIRA-123
       pass
   ```

2. **Project-level Exclusions** (sonar-project.properties):

   ```properties
   # Exclude third-party code
   sonar.exclusions=**/vendor/**,**/node_modules/**

   # Exclude generated code
   sonar.exclusions=**/generated/**
   ```

3. **Quality Gate Exception** (Requires approval):
   - Document the issue in a JIRA ticket
   - Get approval from Tech Lead and Security Team
   - Change the pipeline task itself, in
     [`platform/apps/tekton/golden-path-pipeline.yaml`](../../../platform/apps/tekton/golden-path-pipeline.yaml);
     a PipelineRun cannot switch a gate off
   - Add detailed comment in the PipelineRun explaining the exception
   - Schedule full security review for next sprint

**Note**: the old `runSecurityScan` switch no longer exists. `secrets-scan`, `sonar-scan` and
`scan-image` are tasks in the pipeline, so the only way to skip one is to change the pipeline, which
is reviewed like any other platform change.

**Exception Documentation Template**: paste this into the pull request that changes the pipeline and
into a comment on the PipelineRun:

```markdown
<!-- EXCEPTION: Reason, Issue (JIRA-1234), Approved by (tech lead and security),
     Remediation plan, and Expiration date. -->
```

### 2. Trivy Quality Gates (Container Scanning)

Trivy scans container images for vulnerabilities in OS packages and application dependencies, enforcing severity thresholds on the digest that was just pushed.

#### Default Severity Thresholds

| Severity | Action         | Rationale                 |
| -------- | -------------- | ------------------------- |
| CRITICAL | Pipeline fails | Immediate security risk   |
| HIGH     | Pipeline fails | Significant security risk |
| MEDIUM   | Warning only   | Monitor but allow         |
| LOW      | Warning only   | Acceptable risk           |

#### Configuration in Pipeline

`scan-image` scans the digest that `build-and-push` published, with the filter and exit code fixed
in the task:

```text
trivy image --severity CRITICAL,HIGH --ignore-unfixed --exit-code 1 <image-name>@<digest>
```

`--ignore-unfixed` keeps a CRITICAL or HIGH with no fix from failing the run (KL-13). Those CVEs are
listed in the task's `ignored-cves` result and printed by its second step, so they pass the gate
without disappearing.

#### Customizing Trivy Severity Thresholds

There is no severity parameter: `HIGH,CRITICAL`, `--exit-code 1` and `--ignore-unfixed` live in the
`scan-image` task of
[`platform/apps/tekton/golden-path-pipeline.yaml`](../../../platform/apps/tekton/golden-path-pipeline.yaml).
Changing them changes the gate for every service and is reviewed like the rest of the platform.

The scan task has no source workspace, so a `.trivyignore` in the application repository is not read
today. `--ignore-unfixed` is the one allowance the gate builds in.

#### Override Process for Trivy

**When to Override**: Use overrides only for:

- False positives (vulnerability doesn't apply to your use case)
- Vulnerabilities with no available fix yet (already allowed by `--ignore-unfixed`)
- Accepted risk with documented mitigation

**How to Override**:

1. **Document the exception** in `SECURITY.md` in the repository:

   ```markdown
   # Security Exceptions

   ## Accepted container findings

   ### CVE-2023-12345 (OpenSSL)

   - **Severity**: HIGH
   - **Affected image**: ghcr.io/paruff/my-service
   - **Status**: False positive
   - **Justification**: The vulnerable code path is not reachable; the image runs as non-root behind the ingress.
   - **Approved By**: security-team@example.com
   - **Review Date**: 2024-11-15
   - **Next Review**: 2024-12-15
   ```

2. **Ask the platform team** to add it to the accepted-findings list in the `trivy-scan`
   step of `golden-path-pipeline.yaml`: one entry per CVE, naming the package version as a
   PURL, with an `expired_at` date equal to the Next Review date. From that date the scan
   fails on it again. A PipelineRun cannot override a task's arguments.

**Override Approval Process**:

1. **Identify vulnerability** requiring override
2. **Document justification** in a JIRA ticket
3. **Get approval** from:
   - Security Team (required)
   - Technical Lead (required)
   - Product Owner (for production)
4. **Record the decision** in `SECURITY.md` with a review date
5. **Schedule remediation** before that date
6. **Monitor** for fix availability

### 3. Secrets Scanning (Gitleaks)

Gitleaks scans for hardcoded secrets, API keys, and credentials in the codebase.

#### Default Behavior

- **Action**: Pipeline fails immediately if secrets detected
- **Threshold**: Zero tolerance for secrets in code
- **Configuration**: Automatic, no configuration needed

#### Override Process for Secrets Scanning

**When to Override**: Very rare, only for:

- False positives (pattern matches but not actual secret)
- Test data with no sensitive value
- Public keys or non-sensitive tokens

**How to Override**:

1. **Create or update `.gitleaks.toml`**:

   ```toml
   # .gitleaks.toml

   [allowlist]
   description = "Allowlist for false positives"

   # Allow specific pattern
   regexes = [
       "EXAMPLE_NOT_REAL_KEY",  # Test fixtures
   ]

   # Allow specific file paths
   paths = [
       "tests/fixtures/test-data.json",
       "docs/examples/",
   ]

   # Allow specific commits (use sparingly!)
   commits = [
       "abc123def456",  # Migration commit with dummy data
   ]
   ```

2. **Document in Repository**:

   ```markdown
   # .gitleaks-exceptions.md

   ## Gitleaks Allowlist Exceptions

   ### tests/fixtures/test-data.json

   - **Pattern**: JWT token pattern
   - **Reason**: Test fixture with non-functional token
   - **Approved By**: security-team@example.com
   - **Date**: 2024-11-01
   ```

**IMPORTANT**: Never disable secrets scanning. `secrets-scan` runs
`gitleaks dir . --redact --exit-code 1` on every run and has no switch; skipping it means changing
the pipeline, with the approval above.

## Multi-Gate Enforcement Strategy

The Fawkes platform uses defense-in-depth with multiple quality gates:

```
┌─────────────────────────────────────────────────────────────┐
│                    CI/CD Pipeline Flow                       │
└─────────────────────────────────────────────────────────────┘
                           │
                           ▼
         ┌─────────────────────────────────┐
         │  1. Secrets Scan (Gitleaks)      │
         │     Threshold: Zero tolerance    │
         └─────────────────────────────────┘
                           │
                           ▼ PASS
         ┌─────────────────────────────────┐
         │  2. SonarQube SAST Analysis      │
         │     Threshold: Zero new vulns    │
         └─────────────────────────────────┘
                           │
                           ▼ PASS
         ┌─────────────────────────────────┐
         │  3. Build and push to ghcr.io    │
         │     Buildpacks, tag = short SHA  │
         └─────────────────────────────────┘
                           │
                           ▼
         ┌─────────────────────────────────┐
         │  4. Trivy scan of the digest     │
         │     Threshold: CRITICAL,HIGH     │
         │     that have a fix              │
         └─────────────────────────────────┘
                           │
                           ▼ PASS
         ┌─────────────────────────────────┐
         │  5. Sign and SBOM (cosign)       │
         └─────────────────────────────────┘
                           │
                           ▼
         ┌─────────────────────────────────┐
         │  6. Promote via a GitOps PR      │
         └─────────────────────────────────┘

### Gate Failure Handling

**When a gate fails**:

1. **Pipeline stops immediately** at the failing stage
2. **Notification sent** to team via Mattermost
3. **Detailed report** available in PipelineRun artifacts
4. **SonarCloud link and the Trivy findings** provided for analysis
5. **Metrics recorded** for DORA change failure rate

**Developer workflow**:

1. Review failure details in PipelineRun log
2. Access detailed report (SonarQube UI or Trivy JSON)
3. Fix the identified issues
4. Commit and push changes
5. Pipeline re-runs automatically

## Language-Specific Examples

The `language` parameter picks the lint, test and Sonar settings. Two values work today:

| `language` | Lint and test                                           | Sonar sources   | Sonar tests      | Coverage report                 |
| ---------- | ------------------------------------------------------- | --------------- | ---------------- | ------------------------------- |
| `python`   | `ruff check`, `ruff format --check`, `pytest tests/unit` | `app`           | `tests`          | `coverage.xml`                  |
| `java`     | `mvn -B -ntp verify`                                     | `src/main/java` | `src/test/java`  | `target/site/jacoco/jacoco.xml` |

The params for a Java service:

```yaml
- name: language
  value: java
- name: repo-url
  value: https://github.com/paruff/user-service.git
- name: image-name
  value: ghcr.io/paruff/user-service
- name: app-repo
  value: paruff/user-service
- name: gitops-repo
  value: paruff/user-service-gitops
```

The scan reads its settings from the task, not from the repository: `sonar-scan` passes
`-Dsonar.projectKey` (the `repo-url` basename), the source and test directories above, the coverage
report, `-Dsonar.branch.name=main` and `-Dsonar.qualitygate.wait=true`, so a failing quality gate
stops the run. `sonar-host-url` defaults to `https://sonarcloud.io` with `sonar-organization` `par`;
point both at a self-hosted SonarQube to use that instead.

**Any other language** (`node`, `go`, ...) stops at `sonar-scan` with `unsupported language: <value>`.
Adding one means adding its lint-and-test task and a case in the scan script. Per-repository Sonar
files (`sonar-project.properties`, `pom.xml` properties) are not read by this task.

## Common Failure Scenarios and Remediation

### Scenario 1: SonarQube Detects New Vulnerability

**Error Message**:

```
❌ QUALITY GATE FAILED: FAILED
The code changes did not meet the quality criteria.
Please review the SonarQube analysis for details:
http://sonarqube.fawkes.svc:9000/dashboard?id=my-service&branch=main

Common failure reasons:
- New bugs or vulnerabilities introduced
- Code coverage dropped below threshold
```

**Remediation**:

1. Click the SonarQube link in the build log
2. Review **New Code** tab for introduced issues
3. Fix the identified security vulnerability
4. Ensure tests cover the fix
5. Commit and push

### Scenario 2: Trivy Finds Critical CVE

**Error Message**:

```
Total: 3 (HIGH: 2, CRITICAL: 1)
┌───────────────┬────────────────┬──────────┬───────────────────┐
│   Library     │ Vulnerability  │ Severity │   Fixed Version   │
├───────────────┼────────────────┼──────────┼───────────────────┤
│ openssl       │ CVE-2023-12345 │ CRITICAL │ 3.0.10            │
│ libxml2       │ CVE-2023-67890 │ HIGH     │ 2.11.4            │
└───────────────┴────────────────┴──────────┴───────────────────┘
```

**Remediation**:

**Option A: Update Base Image**:

```dockerfile
# Before
FROM python:3.11-alpine

# After (updated base image with patches)
FROM python:3.11-alpine3.19
```

**Option B: Update Dependencies**:

```dockerfile
# Add explicit update in Dockerfile
RUN apk add --no-cache --upgrade openssl libxml2
```

**Option C: No fix available yet**:
`--ignore-unfixed` already lets it through and lists it in the run's `ignored-cves` result, so
nothing to do but record the mitigation in `SECURITY.md`. A CVE that does have a fix blocks the run
until the base image or the dependency is updated.

### Scenario 3: Secrets Detected

**Error Message**:

```
❌ SECRETS DETECTED IN CODE
Gitleaks has detected potential secrets in your code.

Common secrets detected:
- API keys and tokens
- Passwords and credentials
```

**Remediation**:

1. **Remove the secret** from code
2. **Use environment variables** or Vault
3. **Rotate the secret** if it was committed
4. **Update** `.gitleaks.toml` if false positive

```bash
# Remove from history if committed
git filter-branch --force --index-filter \
  "git rm --cached --ignore-unmatch path/to/file" \
  --prune-empty --tag-name-filter cat -- --all
```

## Monitoring and Metrics

### DORA Metrics Impact

Quality gates affect DORA metrics:

- **Deployment Frequency**: Gates may slow initial deployment but improve over time
- **Lead Time for Changes**: Includes time to fix gate failures
- **Change Failure Rate**: Reduced by catching issues early
- **Time to Restore**: Faster recovery with higher quality code

### Quality Gate Metrics

Monitor quality gate performance in Grafana:

- **Gate Pass Rate**: Percentage of builds passing each gate
- **Average Fix Time**: Time to remediate gate failures
- **Override Rate**: Frequency of overrides (should be < 1%)
- **Top Failures**: Most common issues by type

**Grafana Dashboard**: Security → Quality Gates Overview

## Best Practices

### DO ✅

- **Fix issues immediately** when gates fail
- **Use inline suppressions** with clear comments
- **Document all overrides** with justification
- **Set expiration dates** on temporary exceptions
- **Review overrides regularly** (monthly recommended)
- **Monitor gate metrics** to identify patterns
- **Train team** on common issues and remediation

### DON'T ❌

- **Don't disable gates** without approval
- **Don't leave overrides indefinitely**
- **Don't ignore MEDIUM/LOW** findings entirely
- **Don't commit secrets** even temporarily
- **Don't use same override** across multiple projects
- **Don't skip gate reviews** in retrospectives

## Getting Help

### Resources

- **SonarQube Documentation**: [Quality Gates](https://docs.sonarqube.org/latest/user-guide/quality-gates/)
- **Trivy Documentation**: [Vulnerability Scanning](https://aquasecurity.github.io/trivy/)
- **Gitleaks Documentation**: [Configuration](https://github.com/gitleaks/gitleaks)
- **Architecture**: [ADR-014 SonarQube Quality Gates](../../adr/ADR-014%20sonarqube%20quality%20gates.md)

### Support

For questions or assistance:

1. **Check docs**: [Security Documentation](../security/)
2. **Search examples**: Review other services in the monorepo
3. **Ask team**: #security-help channel in Mattermost
4. **Open ticket**: For policy exceptions or clarifications

### Approval Contacts

- **Security Team**: security-team@example.com
- **Technical Leads**: tech-leads@example.com
- **Platform Team**: platform-team@example.com

## Related Documentation

- [SonarQube Integration](../../../platform/apps/sonarqube/README.md)
- [Trivy Container Scanning](../../../platform/apps/trivy/README.md)
- [Secrets Management](./secrets-management.md)
- [Golden Path Pipeline Usage](../../golden-path-usage.md)
- [Tekton Pipeline Configuration](../tekton-pipeline-configuration.md)

---

**Maintained by**: Fawkes Platform Team
**Last Updated**: December 2024
**Related Issues**: #19 (SonarQube), #20 (Trivy), #21 (Secrets), #22 (Quality Gates)
