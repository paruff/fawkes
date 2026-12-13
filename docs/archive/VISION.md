# ARCHIVED: Fawkes — Vision

> **Archived:** 2026-12-05 | **Replaced by:** `uFawkes.dev/VISION.md` (suite-level) + `fawkes/docs/prd/active.md` (repo 30-day PRD)

---

This document previously served as the fawkes-repo vision. The suite-level vision now lives at **uFawkes.dev/VISION.md** and covers all 7 product repos + 3 golden paths.

The repo-level 30-day rolling PRD lives at **fawkes/docs/prd/active.md** and traces to the suite phase gate.

**Do not update this file.** Update the replacements instead.

---

## Original Content (Preserved for Reference)

### North Star

A self-service internal developer platform that gives delivery teams DORA metrics and a built-in dojo, so that platform engineers can both *run* elite-performing delivery infrastructure and *learn* how it works — not choose one or the other.

### Core Principles

1. **Developer experience is paramount.** Platform engineer/DevOps persona specifically.
2. **Measure everything.** DORA + SPACE instrumentation is load-bearing.
3. **Security is non-negotiable.** Built in, not bolted on.
4. **Learn while building.** Dojo with belt-level curriculum = product differentiator.
5. **Community over features.** Healthy community > feature-complete platform.
6. **Open by default.** Public unless privacy requires otherwise.
7. **Opinionated but extensible.** Golden paths cover 80%; 20% customize.
8. **Multi-cloud from day one.** Design for portability.
9. **Tekton-first CI/CD.** Jenkins retired; all pipelines Tekton in-cluster.

### Non-Goals for Alpha (Now Phase-Gated in Suite Plan)

- No self-service developer portal yet (Phase 2/3)
- No RBAC / production promotion gating yet (Phase 3)
- No 5-key DORA dashboard yet (Phase 2/3)
- No GCP support yet (explicitly deferred)
- No enterprise support/certification partnerships yet
- Jenkins is retired

### Riskiest Assumption

Platform engineers choose teachable over invisible platforms. If wrong, dojo investment is dead weight.

---

## Migration Map

| Old Section | New Location |
|---|---|
| North Star, Principles, Riskiest Assumption | `uFawkes.dev/VISION.md` |
| Non-Goals for Current Stage | `uFawkes.dev/VISION.md` (phase-gated) + `suite-release/plan.md` |
| How This Connects table | `docs/planning/LEAN_PLANNING_SYSTEM.md` |
| Platform strategy (monoliths, DORA) | `docs/prd/active.md` (repo-specific) |
