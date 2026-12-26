# Fawkes DORA Metrics — Rework Rate

> **AGENTS.md reference:** Section 9 — Fawkes-Specific Principles
> Rework rate is tracked here and checked weekly via `scripts/weekly-metrics.sh`.

---

## 1. Rework Rate Definition

**Resolved 2026-09-16**, grounded in Google DORA's AI-era research (referenced in
`docs/research/dora/README.md`: the 2025 DORA AI Capabilities Model, the 2025 State of
AI-Assisted Software Development report, and the 2026 ROI of AI-Assisted Software
Development report). Those three PDFs are image/CID-font marketing documents with no
extractable text layer via this repo's available tooling, so the definition below is
grounded in the DORA 2026 framing already embedded in this repo's own Grafana panel
(`platform/apps/grafana-dashboards/dora-metrics-dashboard-configmap.yaml`): *"Fraction of
AI output requiring rework (5th DORA metric, DORA 2026)."*

**Rework rate** = the percentage of AI-assisted merged PRs (commits carrying this repo's
own `Co-Authored-By: Claude` attribution trailer) that needed a fix/revert follow-up PR
within seven days of merging. This approximates "AI output requiring rework" using signals
this repo already produces — no new label convention, no IDE-level suggestion
accept/reject telemetry Fawkes doesn't collect.

Two other definitions exist elsewhere in this repo's history and are superseded by this
one: ADR-016's "Jenkins rebuilds / unique commits" (dead — Jenkins was replaced by Tekton,
see the ADR index) and `docs/research/dora/README.md`'s "PR labels (rework) / total PRs"
proxy (never implemented — no label convention was ever adopted).

| Threshold | Status                     | Action                                                 |
| --------- | -------------------------- | ------------------------------------------------------ |
| < 10 %    | 🟢 **GREEN — Healthy**     | No action required. Continue current practices.        |
| 10 – 20 % | 🟡 **YELLOW — Watch**      | Review recent PRs for patterns. Schedule a retro item. |
| > 20 %    | 🔴 **RED — Stop features** | Halt new feature work. Conduct a root-cause analysis.  |

These thresholds align with DORA's definition of *change failure rate* and are applied to
the Fawkes mono-repo across all layers (services, infra, platform, scripts, docs).

**Known limitation**: `scripts/weekly-metrics.sh` counts a fix/revert PR as a follow-up
based on time proximity (merged within 7 days), not file-overlap with the AI PR it's
"reworking" — see the script's header comment for why (added API cost on a repo that
regularly merges 200+ PRs per 14 days). Read the computed rate as an upper bound.

---

## 2. How to Compute the Rework Rate

`scripts/weekly-metrics.sh` computes this directly from GitHub via the `gh` CLI — no
DevLake dependency (DevLake was decommissioned 2026-09-16 in favor of native PromQL DORA
metrics, see `platform/apps/prometheus/rules/dora.yml`).

```bash
./scripts/weekly-metrics.sh            # updates section 3's baseline table
./scripts/weekly-metrics.sh --dry-run  # prints the status without writing the table
```

It prints the traffic-light status plus the underlying counts (`reworked/total AI-assisted
PRs`) and the per-skill table, and updates both tables below (`--dry-run` writes nothing). Requires `gh auth login` to have been run
locally or in CI.

---

## 3. Current Baseline

> **Status as of last update:** 🔴 RED (2026-09-16) — first real baseline, established during
> this session's methodology switch from DevLake to GitHub-derived data. See the "Known
> limitation" note in Section 1: this reading is inflated by the session's own unusually
> high fix-commit volume and the lack of file-overlap checking, not a steady-state signal.

| Week | Rework Rate | Status | Notes                                        |
| ---- | ----------- | ------ | -------------------------------------------- |
| 2026-09-16 | 98.0 % | RED | Auto-updated by weekly-metrics.sh (50/51 AI-assisted PRs) |

*This table is updated automatically by `scripts/weekly-metrics.sh` during the weekly
metrics review run.*

### Rework per skill

Each AI-assisted PR's skills come from the `Skills-Used:` trailer on its commits (spec:
`docs/ai-sdlc/skills-suite/spec.md`). Over 28 days, per skill: PRs, reworked (the 7-day
follow-up test above), rate, and points above or below the rate of all AI-assisted PRs in
the same 28 days. A PR with no trailer is `unknown`; fewer than 5 PRs shows `n<5` and no
verdict. Read only the "vs baseline" column: the absolute rate inherits the upper bound
above. The weekly run rewrites the block below; the overall rate stays 7 days.

<!-- skills-rework:start -->

*No report yet.*

<!-- skills-rework:end -->

---

## Hook escape rate

**Definition**: of the last 30 merged PRs, the percentage whose *first* CI run failed on a check a
local hook also covers (Pre-commit, Commit Lint). A rework signal: the hook should have caught it
before push. **Target < 10 %.** Compute with `scripts/hook-escape-rate.sh [N]` (needs `gh auth login`).
Bypass trailers (`Skip-Hooks:`, `No-Verify:`) fail `ci-commit-lint.yml` outright.

| Date       | Escape rate | Notes                              |
| ---------- | ----------- | ---------------------------------- |
| 2026-12-06 | 3.3 %       | 1/30 merged PRs; first measurement |

---

## 4. Weekly Review Process

The weekly metrics review ensures that rework rate stays within the healthy threshold and
that any degradation is caught early.

### When

Every **Monday at 09:00 UTC** (or the first working day of the week).

### Who

- Platform Engineering lead (owns the review)
- One rotating team member (shadow reviewer)

### Steps

```bash
# 1. Run the metrics script — it queries GitHub via `gh` and updates this file
./scripts/weekly-metrics.sh

# 2. Check the terminal output for the traffic-light status
#    GREEN  → no action
#    YELLOW → add retro item to this week's board
#    RED    → create a P1 issue, pause new features

# 3. Commit the updated baseline table (section 3 above) with message:
#    chore(metrics): weekly rework rate update YYYY-MM-DD
```

### Escalation

| Status    | Escalation path                                                                      |
| --------- | ------------------------------------------------------------------------------------ |
| 🟢 GREEN  | No escalation                                                                        |
| 🟡 YELLOW | Post summary in `#platform-engineering` Mattermost channel                           |
| 🔴 RED    | Page on-call lead, open a P1 issue, freeze feature merges via branch protection rule |

---

## Change Failure Rate

**Recording rule:** `dora:change_failure_rate:ratio30d`, defined in
`platform/apps/prometheus/rules/dora.yml` and deployed through
`prometheus-application.yaml`. Shown on the "Fawkes — DORA Metrics" dashboard.

```promql
(sum(dora:argocd_syncs:increase30d{phase="Failed"}) or 0 * sum(dora:argocd_syncs:increase30d))
/
(sum(dora:argocd_syncs:increase30d) > 0)
```

`dora:argocd_syncs:increase30d` is Argo CD's sync counter over 30 days, per series.

**What it measures:** the share of Argo CD sync operations in the last 30 days that
ended `Failed`, across all applications. The unit is a ratio from 0 to 1.

**Known limitations.** Read it as a proxy, not as DORA's change failure rate:

- A sync that succeeds and then breaks the service is not counted. DORA counts
  deployments that cause a failure in production; this counts syncs that fail to apply.
- Retries of one bad change each count. So do syncs that change no application code.
- Per service, use `dora:change_failure_rate:ratio30d_by_app` (one value per Argo CD
  application). Per-service lead time is
  `dora:lead_time_hours:p50_30d_by_app`.
- With no syncs in the window the result is empty, not zero. With syncs and no
  failure it is zero. A new series' first syncs are counted.
- A series sampled only once adds nothing. After a gap over 5 days, or while
  Prometheus holds under 35 days of history, every earlier sync counts as new.
- Data maturity: the rules were checked against a development cluster on 2026-09-16
  with only a handful of real runs. There is no production history behind any value.

**Rework rate has two meanings here.** Section 1 (AI-assisted PRs, computed by
`scripts/weekly-metrics.sh`) is the definition of record. The dashboard panel
"Rework Rate (extra syncs per app)" reads `dora:rework_rate:ratio`, a different proxy
from Argo CD sync counts. Do not compare the two.

---

## 5. Related Metrics

DORA's five software delivery metrics, and what Fawkes shows for each today. Prometheus computes
them all; see `platform/apps/prometheus/rules/dora.yml`. Most are stand-ins, so don't
compare them with DORA's published figures. They show direction, not a level to reach.

| DORA metric | What Fawkes shows today | Same thing? | Source |
| --- | --- | --- | --- |
| Change lead time | How long the Tekton pipeline ran | No. It leaves out review, waiting and the production promotion | `dora:lead_time_hours:p50_30d` |
| Deployment frequency | Successful Argo CD syncs per day | Partly. It counts every environment | `dora:deployment_frequency:rate30d` |
| Failed deployment recovery time | How long outages open now have lasted | No. Past recoveries aren't recorded | `dora:outage_age_hours:current` |
| Change fail rate | Failed syncs over all syncs; a second rate counts incidents soon after a sync | Partly. It counts every environment | `dora:change_failure_rate:ratio30d` |
| Deployment rework rate | Extra syncs per app | No. DORA counts unplanned deployments made because of a production incident | `dora:rework_rate:ratio` |

The rework rate in sections 1 to 4 is about pull requests in this repository
(`scripts/weekly-metrics.sh`), and isn't DORA's deployment rework rate either.

The series called `dora:lead_time_hours:*` keep their name so that their history carries on. The plan for
measuring real lead time is [`dora-lead-time`](ai-sdlc/dora-lead-time/plan.md).

---

## 6. See Also

- `scripts/weekly-metrics.sh` — automated weekly data collection
- `platform/apps/prometheus/rules/dora.yml` — the other 4 DORA keys (native PromQL)
- `docs/runbooks/` — incident runbooks
- `docs/AGENTS.md` Section 9 — platform principles
- `docs/research/dora/README.md` — DORA research reference table

## AI-Readiness Metrics

> Last updated: 2026-03-13 by `scripts/check-ai-readiness.sh`
> Threshold: >= 80% GREEN | 50-79% YELLOW | < 50% RED

| Service                 | Type-hints  | Docstrings   | Unit Tests | BDD |
| ----------------------- | ----------- | ------------ | ---------- | --- |
| analytics-dashboard     | 9/27 (33%)  | 27/27 (100%) | N          | Y   |
| devex-survey-automation | 1/21 (4%)   | 21/21 (100%) | N          | N   |
| discovery-metrics       | 0/24 (0%)   | 24/24 (100%) | N          | Y   |
| experimentation         | 13/34 (38%) | 34/34 (100%) | N          | Y   |
| feedback-bot            | 5/9 (55%)   | 9/9 (100%)   | N          | Y   |
| feedback                | 21/43 (48%) | 40/43 (93%)  | N          | Y   |
| friction-bot            | 2/8 (25%)   | 8/8 (100%)   | N          | N   |
| insights                | 2/23 (8%)   | 23/23 (100%) | N          | Y   |
| mcp-k8s-server          | 0/3 (0%)    | 0/3 (0%)     | N          | N   |
| nps                     | 2/11 (18%)  | 11/11 (100%) | N          | N   |
| rag                     | 0/8 (0%)    | 8/8 (100%)   | Y          | Y   |
| smart-alerting          | 13/30 (43%) | 30/30 (100%) | N          | Y   |
| space-metrics           | 8/21 (38%)  | 21/21 (100%) | N          | Y   |
| vsm                     | 3/15 (20%)  | 15/15 (100%) | N          | N   |
