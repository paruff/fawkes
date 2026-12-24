---
name: severity-classification
description: "Assign an incident a severity from SEV1 to SEV5 by its impact, blast radius and error budget burn rate"
license: MIT
compatibility: Claude Code, GitHub Copilot, OpenCode, Cursor, Codex, Gemini CLI
metadata:
  author: paruff
  suite: uFawkesAI
when_to_use:
- assigning or reviewing an incident's severity
- weighing impact, blast radius or error budget burn rate
when_not_to_use:
- working out why the incident happened (use root-cause-hypothesis)
- a full incident triage (use incident-triage)
inputs:
  incident:
    type: string
    description: the incident data and impact analysis
  error_budget:
    type: string
    description: the error budget data for the affected services
outputs:
  report:
    type: json
    description: severity.json with the severity and the factors behind it
escalation: When the factors point to different severities, take the most severe and say which factor set it
---

# Skill: Severity Classification

> **Load trigger:** `"load severity-classification skill"` > **DORA:** Cap 4 (AI Policy)
> **Token cost:** Low

## Purpose

Assign severity levels (SEV1–SEV5) to incidents.

## Responsibilities

- Evaluate impact
- Evaluate blast radius
- Evaluate error budget burn rate
- Assign severity

## Inputs

- Incident data
- Impact analysis
- Error budget data

## Outputs

- `severity.json`

## Severity Rules

### Impact Factors

| Factor         | Low   | Medium      | High     |
| -------------- | ----- | ----------- | -------- |
| Users affected | < 10% | 10-50%      | > 50%    |
| Revenue impact | None  | < $1K/hr    | > $1K/hr |
| Data loss      | None  | Partial     | Complete |
| SLA breach     | No    | Approaching | Yes      |

### Blast Radius

| Scope             | Severity  |
| ----------------- | --------- |
| Single pod        | SEV4/SEV5 |
| Single service    | SEV3      |
| Multiple services | SEV2      |
| Entire cluster    | SEV1      |
| Multiple clusters | SEV1      |

### Error Budget Burn Rate

| Burn Rate | Severity |
| --------- | -------- |
| > 14.4x   | SEV1     |
| > 6x      | SEV2     |
| > 3x      | SEV3     |
| > 1x      | SEV4     |

## Process

1. Rate the incident against "Impact Factors", "Blast Radius" and "Error Budget Burn Rate".
2. Take the most severe result as the severity.
3. Report in the "Output Format".

## Output Format

```json
{
  "skill": "severity-classification",
  "incident_id": "INC-123",
  "severity": "SEV2",
  "factors": {
    "users_affected_percent": 35,
    "revenue_impact_per_hour": 500,
    "blast_radius": "multiple-services",
    "error_budget_burn_rate": 8
  }
}
```

## Success Criteria

- Correct severity classification
- Factors documented
- Consistent classification across incidents
