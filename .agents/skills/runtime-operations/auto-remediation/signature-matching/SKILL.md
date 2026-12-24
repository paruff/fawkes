---
name: signature-matching
description: "Match logs and metrics to known failure signatures, and say whether each match can be auto-remediated"
license: MIT
compatibility: Claude Code, GitHub Copilot, OpenCode, Cursor, Codex, Gemini CLI
metadata:
  author: paruff
  suite: uFawkesAI
when_to_use:
- matching logs or metrics to a known failure signature
- deciding whether a failure can be auto-remediated
when_not_to_use:
- running the remediation (use remediation-action-execution)
- a whole remediation from incident to report (use auto-remediation)
inputs:
  logs:
    type: string
    description: logs from the affected resources
  metrics:
    type: string
    description: metrics from the affected resources
  signatures:
    type: string
    description: the known signature database
outputs:
  report:
    type: json
    description: signature-match.json with each match, its confidence and the recommended remediation
escalation: A LOW confidence match, or a signature marked not auto-remediable, goes to a human instead of a remediation
---

# Skill: Failure Signature Matching

> **Load trigger:** `"load signature-matching skill"` > **DORA:** Cap 4 (AI Policy)
> **Token cost:** Low

## Purpose

Identify known failure patterns that can be auto-remediated.

## Responsibilities

- Match logs to known signatures
- Match metrics to known patterns
- Produce remediation recommendation
- Classify severity of match

## Inputs

- Logs
- Metrics
- Known signature database

## Outputs

- `signature-match.json`

## Known Signatures

| Signature         | Pattern                         | Auto-Remediable   |
| ----------------- | ------------------------------- | ----------------- |
| CrashLoopBackOff  | Pod restart count > 5 in 10 min | Yes               |
| OOMKilled         | Exit code 137                   | Yes               |
| ImagePullBackOff  | Image not found                 | No (config issue) |
| Stuck terminating | Pod in Terminating > 5 min      | Yes               |
| Memory pressure   | Node memory > 90%               | Yes               |
| CPU throttling    | CPU throttling > 50%            | Yes               |

## Matching Rules

### Log Signatures

- [ ] Exact string match
- [ ] Regex pattern match
- [ ] Log rate anomaly (too many errors)

### Metric Signatures

- [ ] Threshold breach (value > threshold)
- [ ] Rate of change (spike detection)
- [ ] Duration (sustained condition)

### Confidence Levels

| Level  | Description                      | Action                         |
| ------ | -------------------------------- | ------------------------------ |
| HIGH   | Exact match to known signature   | Auto-remediate                 |
| MEDIUM | Partial match, likely same issue | Auto-remediate with validation |
| LOW    | Similar pattern, uncertain       | Escalate to human              |

## Process

1. Compare logs and metrics with "Known Signatures" using "Matching Rules".
2. Set each match's level from "Confidence Levels".
3. Report in the "Output Format".

## Output Format

```json
{
  "skill": "signature-matching",
  "matches": [
    {
      "signature": "CrashLoopBackOff",
      "resource": "pod/my-app-abc123",
      "confidence": "HIGH",
      "evidence": "Pod restarted 7 times in last 10 minutes",
      "remediation": "restart-pod"
    }
  ]
}
```

## Success Criteria

- Accurate signature detection
- Confidence level assigned
- Remediation action recommended
