# Intent: one page per service, with its value stream

**Traces to:** #3177 (milestone 0.7 Heads-up display, AC-CP-01 and AC-CP-05), [`plan.md`](plan.md), the release roadmap's tool table (`docs/ai-sdlc/release-roadmap/plan.md`).

**Who:** a delivery team that already has its own tools (a tracker, a CI server, dashboards, on-call) and a platform team that doesn't want to replace them.

**Job:** open one Backstage page for a service and reach its repo, pipeline, board, image, dashboards and on-call from there. On the same page, see how work flows from issue to production and how long each stage takes.

**Why now:** "keep your tools" is the 0.7 to 1.0 promise. A team won't trust a portal that only knows about Fawkes's own tools, and 0.8 (live status) and 1.0 (DORA from any pipeline) build on this page.

**Outcome:** the criteria in [`spec.md`](spec.md) pass, each with a linked test, run or screenshot.

## Non-goals

- Live status from other tools (0.8, #3178) and DORA from other tools (1.0, #3179).
- Installing anything in a team's tools, or storing their credentials, in 0.7.
- Waiting on adopter engagement for a release (roadmap R4).
