# Plan: accessibility-testing and devex-dashboard BDD features become Jest and dashboard tests

KL-19, paruff/fawkes#2706 (part 2 of 2; part 1 is `plan.md`).

- accessibility-testing.feature (14 scenarios): its steps checked that strings such as `jest-axe` and
  `toHaveNoViolations` appeared in files. The real gates already run in CI (`accessibility-testing.yml`: axe via
  `npm run test:a11y:ci`, Lighthouse with an accessibility `minScore` of 0.9 at error level, PR comments, issues on
  failure). The gap was coverage: the axe suite rendered 6 of 42 components. New
  `design-system/src/stories.a11y.test.tsx` axe-checks every story of every component (61 stories) through
  `composeStories`, so a new component or story is covered without editing the test; it runs in the same CI job
  (`--testPathPattern=a11y`).
- devex-dashboard.feature (15 scenarios, no step definitions, never ran): new `tests/unit/test_devex_dashboard.py`
  checks sections, refresh, the team filter, annotations and the critical alerts against
  `services/space-metrics`'s emitted metric names.

Found, not fixed:
- The loading Button's spinner has `aria-label` without a role (`test.failing`, paruff/fawkes#2846).
- 41 of 42 design-system components are placeholder `div`s, so axe passing proves little for them
  (paruff/fawkes#2847).
- 23 of 29 DevEx dashboard metrics and 11 alert metrics are never emitted, the `team` label does not exist, and the
  alerts are a ConfigMap the Prometheus Operator never loads (strict `xfail`s, paruff/fawkes#2848).

Not ported: color contrast in jsdom (Lighthouse covers it in a real browser), keyboard and screen-reader behaviour of
components that do not exist yet, Grafana export and snapshot features. `devex-dashboard.feature` is deleted here; the
accessibility feature and its 428-line step file go with #2714.

## Verification Strategy

- Jest: 61 stories pass axe, the known violation is `test.failing`; `npm run test:a11y:ci` 71 pass. Rendering an
  unlabelled checkbox input in `Checkbox` failed its story; restored. eslint, prettier and tsc clean.
- Dashboard: 3 pass, 4 xfail. Changing the refresh, renaming an alert and renaming the health-score metric each failed
  one test; restored.
