# Plan: block vulnerable new dependencies

Adopts uFawkesPipe's `reusable-dependency-review` (see
`ci-optimization/mapping.md`, which noted it fits as is).

## Verification Strategy

- actionlint and workflow schema checks (pre-commit).
- On the PR branch, add a dependency with a known HIGH vulnerability, link the
  red run, then remove it and link the green one.
