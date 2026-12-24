---
name: log-field-completeness
description: "Ensure every service's logs carry the required fields, with valid timestamp, level, service and trace_id formats"
license: MIT
compatibility: Claude Code, GitHub Copilot, OpenCode, Cursor, Codex, Gemini CLI
metadata:
  author: paruff
  suite: uFawkesAI
when_to_use:
- checking that trace_id, span_id, service, version, timestamp and level are present
- checking the format of those fields
when_not_to_use:
- checking log volume under load (use log-volume-rate-testing)
- a full log schema review (use log-schema-validation)
inputs:
  logs:
    type: string
    description: log samples from each service
outputs:
  report:
    type: json
    description: log-field-report.json with field presence per service
escalation: If a service sends no logs at all, report it as missing rather than as 0% field presence
---

# Skill: Log Field Completeness

> **Load trigger:** `"load log-field-completeness skill"` > **DORA:** Cap 6 (Operational Visibility)
> **Token cost:** Low

## Purpose

Ensure all required log fields are present across all services.

## Responsibilities

- Validate presence of trace_id, span_id, service, version
- Validate timestamp format
- Validate log level correctness

## Inputs

- Log samples

## Outputs

- `log-field-report.json`

## Required Fields Check

| Field       | Presence Threshold | Action if Missing |
| ----------- | ------------------ | ----------------- |
| `timestamp` | 100%               | Block             |
| `level`     | 100%               | Block             |
| `service`   | 100%               | Block             |
| `message`   | 100%               | Block             |
| `trace_id`  | 100%               | Block             |
| `span_id`   | 100%               | Block             |
| `version`   | 95%                | Warn              |

## Validation Rules

- [ ] All required fields present
- [ ] Timestamp in ISO 8601
- [ ] Log level one of: debug, info, warn, error
- [ ] service is kebab-case
- [ ] trace_id is 32 hex chars

## Process

1. Measure each field's presence against "Required Fields Check".
2. Tick "Validation Rules".
3. Report in the "Output Format".

## Output Format

```json
{
  "skill": "log-field-completeness",
  "status": "pass | fail",
  "total_logs": 10000,
  "fields": {
    "timestamp": { "present": 10000, "missing": 0, "status": "pass" },
    "trace_id": { "present": 9995, "missing": 5, "status": "fail" },
    "service": { "present": 10000, "missing": 0, "status": "pass" }
  }
}
```

## Success Criteria

- No missing required fields
