# Plan: point AT-E3-007 at the event-tracking Jest tests

KL-19, paruff/fawkes#2711. `event-tracking.feature` is replaced by `design-system/src/analytics/analytics.test.ts`
(#2863) and deleted in #2864. Its users move with it: `tests/acceptance/run-test.sh` (AT-E3-007) runs
`npx jest src/analytics` in the design system, `scripts/validate-at-e3-007.sh` checks the tests exist, and
`tests/acceptance/README.md` links the tests and the real source paths (two links named a non-existent
`design-system/backstage-plugin/` directory).

## Verification Strategy

- `bash -n` clean on both scripts; `grep -rn event-tracking.feature` finds only docs/archive. Merge with #2864.
