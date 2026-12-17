# Plan: production promotion waits on an approval (#3034)

**Traces to:** [`../production-elite-delivery/spec.md`](../production-elite-delivery/spec.md) §2 |
**Epic:** #1806 (AC-P3-01, back end) | **Status:** Draft, 2026-12-17. The owner asked for the
draft on #1805's session; nothing here was run on GitHub or a cluster.

## What this does

Adds `.github/workflows/promote-to-production.yml`. A person starts it with a service and a
version. The `request` job logs the request. The `approved` job runs in the GitHub
environment `production` and so waits for a reviewer. After approval it reads the approvals
for its own run and writes the approver and time to the job summary and a log line. If no
approval is found it fails, so a promotion is never recorded without one.

## What this does not do

- It does not sync production. That needs the production Rollout (#3029) and a deploy step.
- It does not create the `production` environment or its reviewers. That is a repository
  setting (Settings, Environments), and today only `terraform-apply` has required reviewers.
- It does not emit an OpenTelemetry span. A GitHub runner cannot reach the in-cluster
  collector; the log line and summary are the record until a span path exists.
- It does not add the Backstage prompt (#3035) or the chaos-run trigger (#3036).

## Verification Strategy

1. `pytest tests/unit/test_promotion_workflow.py` passes: the gate, the record and the
   safety rules are checked in the YAML. Written first and seen failing.
2. Not yet proven, needs GitHub: the `approvals` endpoint
   (`GET /repos/{owner}/{repo}/actions/runs/{run_id}/approvals`) returns the approver for a
   run that waited. Verify against the current GitHub REST docs before relying on it.
3. Exit evidence for #3034, after the `production` environment exists: one run that waited
   and was approved, one that was rejected, each with its GitHub run link.
