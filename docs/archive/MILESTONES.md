# ARCHIVED: Fawkes — Milestones

> **Archived:** 2026-12-05 | **Replaced by:** `uFawkes.dev/docs/ai-sdlc/suite-release/plan.md` (Phase 0–6) + `fawkes/docs/prd/active.md` (30-day goals)

---

This document previously tracked phase gates (H1/H2/H3) and plane requirements. The cross-repo phase plan now lives in the **suite-release plan** at uFawkes.dev. The repo's 30-day rolling goals live in **docs/prd/active.md**.

**Do not update this file.** Update the replacements instead.

---

## Original Content (Preserved for Reference)

### Phase Gates (H1/H2/H3)

- **H1 Alpha:** Commit→staging in one run; 2 DORA keys; no P0 security
- **H2 Beta:** Quality gates block; canary+rollback; 4 DORA keys; SSO
- **H3 Production:** Production traffic; RBAC; error-budget rollback; 5 DORA keys

### Plane Requirements per Phase

| Phase | Planes |
|---|---|
| H1 | Pipeline, GitOps, Observability, DORA (2-key) |
| H2 | + Security (quality gates), Progressive Delivery, DevEx (basic), DORA (5-key) |
| H3 | + DevEx (deep), Progressive Delivery (prod), Security (deep), Resources |

### Release Gates

- `reusable-main-ci-guard.yml` passes
- Conventional Commits on every commit
- Layer tests pass
- CHANGELOG.md current
- Version tag cut
- Golden-path-verification workflow passing (not just "PRs merged")

### Traceability to Vision Principles

Each milestone area mapped to VISION.md principle (Security, Measure Everything, etc.)

---

## Migration Map

| Old Section | New Location |
|---|---|
| H1/H2/H3 phase gates | `uFawkes.dev/docs/ai-sdlc/suite-release/plan.md` (Phase 0–6) |
| Plane requirements | Suite plan Phase requirements + `docs/prd/active.md` goals |
| Release gates | `AGENTS.md` §9 + `docs/RELEASE.md` |
| Milestone→Vision traceability | `uFawkes.dev/VISION.md` principles |
| Deliverable status tables | `docs/prd/active.md` Goals + Project #7 |
| PLATFORM_STATUS.md reference | Direct (machine-generated reality check) |
