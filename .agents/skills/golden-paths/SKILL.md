---
name: golden-paths
description: "Validate that a project follows Fawkes conventions for testing, security, observability and release"
license: MIT
compatibility: Claude Code, GitHub Copilot, OpenCode, Cursor, Codex, Gemini CLI
metadata:
  author: paruff
  suite: uFawkesAI
when_to_use:
- checking a project against Fawkes testing, security, observability and release conventions
- finding where a project deviates from the golden paths
when_not_to_use:
- scaffolding a new service from a golden-path template (use golden-path-template)
- reviewing an Argo CD Application manifest (use argocd-app-review)
inputs:
  project:
    type: path
    description: project root with its configuration, test, security and observability files
outputs:
  report:
    type: json
    description: golden-paths-report.json with per-area status, issues and a score
escalation: If the project has no files for an area, mark that area fail with the missing item rather than skipping it, and ask before scoring a project of an unknown type
---

# Skill: Golden Paths

> **Load trigger:** `"load golden-paths skill"` > **DORA:** Cap 3 (AI-Accessible Internal Data)
> **Token cost:** Low

## Purpose

Ensure projects follow Fawkes conventions for testing, security, observability, and release.

## Responsibilities

- Validate testing patterns
- Check security compliance
- Verify observability setup
- Ensure release conventions
- Detect deviations from golden paths

## Dependencies

| Skill    | Relationship              |
| -------- | ------------------------- |
| `build`  | Validates build output    |
| `review` | Validates review findings |

## Inputs

- Project structure
- Configuration files
- Test files
- Security configurations
- Observability configurations

## Outputs

- `golden-paths-report.json`

## Validation Rules

### Testing

- [ ] Test framework configured
- [ ] Test files exist
- [ ] Coverage thresholds defined
- [ ] CI test stage present

### Security

- [ ] No hardcoded secrets
- [ ] Dependency scanning configured
- [ ] Container scanning configured
- [ ] SAST configured

### Observability

- [ ] Metrics endpoint defined
- [ ] Health check endpoint defined
- [ ] Structured logging configured
- [ ] Tracing configured

### Release

- [ ] Semantic versioning used
- [ ] Changelog maintained
- [ ] Release notes generated
- [ ] Artifacts signed

## Process

1. Read the project's structure, configuration, tests, security and observability files ("Inputs").
2. Check every item under "Validation Rules" for testing, security, observability and release.
3. Write `golden-paths-report.json` in the "Output Format" and compare the score with "Success Criteria".

## Output Format

```json
{
  "skill": "golden-paths",
  "status": "pass | fail",
  "validation": {
    "testing": {
      "status": "pass | fail",
      "issues": []
    },
    "security": {
      "status": "pass | fail",
      "issues": []
    },
    "observability": {
      "status": "pass | fail",
      "issues": []
    },
    "release": {
      "status": "pass | fail",
      "issues": []
    }
  },
  "score": 85
}
```

## Success Criteria

- All golden path checks pass
- No critical deviations
- Score above threshold (80%)
