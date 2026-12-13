# Plan: every link in the research docs leads somewhere (#2880)

23 relative links in the journey maps, personas and usability guide pointed at pages that never existed. Each now points
at the page that does (ArgoCD sync how-to, scaffolding runbook, observability index, distributed tracing, contributing,
golden-path template tutorial, journey maps README, interview guides, insights README, consent form, session recording
setup), or, where nothing matches (implementation handoff, roadmap, feature-request template, business value mapping),
the bullet is removed.

## Verification Strategy

- Red: the three `@known-gap-2880` scenarios failed under `--runxfail` (#2881).
- Green: tags removed, `21 passed` across the journey-mapping, user-personas and usability-testing features.
