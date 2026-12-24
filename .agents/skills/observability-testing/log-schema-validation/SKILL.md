---
name: log-schema-validation
description: "Ensure Fawkes components emit structured, consistent JSON logs with the required fields and no plaintext secrets"
license: MIT
compatibility: Claude Code, GitHub Copilot, OpenCode, Cursor, Codex, Gemini CLI
metadata:
  author: paruff
  suite: uFawkesAI
when_to_use:
- validating JSON log structure, required fields or log levels across services
- checking logs for plaintext secrets
when_not_to_use:
- checking only required-field presence (use log-field-completeness)
- checking only log volume under load (use log-volume-rate-testing)
- checking traces rather than logs (use trace-propagation-testing)
inputs:
  logs:
    type: string
    description: logs from PIPE, OBS and the GitOps controllers
outputs:
  report:
    type: json
    description: log-schema.json, plus log-anomalies.txt for lines that fail
escalation: If a log line holds what looks like a real secret, report the service and line number only, never the value, and flag it to the platform owner
---

# Skill: Log Schema Validation

> **Load trigger:** `"load log-schema-validation skill"` > **DORA:** Cap 6 (Operational Visibility)
> **Token cost:** Low

## Purpose

Ensure all Fawkes components (OBS, PIPE, CLI, agents) emit structured, consistent, machine-parseable logs.

## Responsibilities

- Validate JSON log structure
- Validate required fields (timestamp, level, service, trace_id)
- Validate log levels
- Validate no plaintext secrets
- Validate log volume under load

## Inputs

- Logs from PIPE, OBS, GitOps controllers

## Outputs

- `log-schema.json`
- `log-anomalies.txt`

## Sub-Skills

| Skill                                      | Purpose                            |
| ------------------------------------------ | ---------------------------------- |
| `log-schema-validation/log-field-completeness` | Ensure all required fields present |
| `log-schema-validation/log-volume-rate-testing` | Ensure log volume within limits |

## Required Fields

| Field       | Type   | Format                | Required |
| ----------- | ------ | --------------------- | -------- |
| `timestamp` | string | ISO 8601              | Yes      |
| `level`     | string | info/warn/error/debug | Yes      |
| `service`   | string | kebab-case            | Yes      |
| `message`   | string | non-empty             | Yes      |
| `trace_id`  | string | 32 hex chars          | Yes      |
| `span_id`   | string | 16 hex chars          | Yes      |
| `version`   | string | semver                | Yes      |

## Validation Rules

- [ ] All logs valid JSON
- [ ] All required fields present
- [ ] Timestamp in ISO 8601
- [ ] Log level valid
- [ ] No plaintext secrets in log values
- [ ] trace_id format correct

## Tools

- Loki
- jq
- logfmt validators

## Process

1. Check each log line against "Required Fields" and run the sub-skills in "Sub-Skills".
2. Tick "Validation Rules".
3. Report in the "Output Format".

## Output Format

```json
{
  "skill": "log-schema-validation",
  "status": "pass | fail",
  "total_logs": 10000,
  "valid": 9995,
  "invalid": 5,
  "violations": [{ "line": 1234, "field": "trace_id", "issue": "missing" }]
}
```

## Success Criteria

- 100% structured logs
- No schema violations
- No leaked secrets
