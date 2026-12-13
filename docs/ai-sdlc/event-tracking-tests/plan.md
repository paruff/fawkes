# Plan: event-tracking becomes Jest tests of the analytics library

KL-19, paruff/fawkes#2711. `event-tracking.feature` (36 scenarios) had no step definitions. It describes the design
system's TypeScript analytics library (`design-system/src/analytics/`), which had no tests. Running Gherkin against
TypeScript needs a new, stale dependency (jest-cucumber, last release July 2024), so the maintainer chose plain Jest:
this is a developer library, not a stakeholder feature.

Change: `design-system/src/analytics/analytics.test.ts` (runs in the design system's Jest CI): the schema has 10+
categories, 20+ actions and 60+ predefined events, each with a known category and action, a label and a distinct
Plausible name; the tracker loads the Plausible script once for its domain from the Plausible server, skips localhost
unless asked, sends events with their label, value and properties (dropping empty ones), rejects invalid events, and
sends page views and custom events; the middleware runs in order and stops when an event is dropped, enriches without
overriding, samples, rate-limits and de-duplicates.

Found, not fixed: events queued while tracking is disabled are never sent after re-enabling (`it.failing`,
paruff/fawkes#2862). Also, nothing in the repo uses this library (the feature's "Backstage is instrumented" claim is
false; Backstage has its own Plausible config) and the middleware is not wired into the tracker (noted on #2862).

Not ported: per-scenario lists of event names being "tracked" (covered by the schema checks) and anything needing a
running Plausible. The feature file is deleted in a follow-up PR (size gate).

## Verification Strategy

- 13 pass (one `it.failing`). eslint, prettier and tsc clean.
- Red: another script path, not dropping null properties, another name separator each failed one test; applying the
  fix for #2862 made the `it.failing` test fail as intended. All restored.
