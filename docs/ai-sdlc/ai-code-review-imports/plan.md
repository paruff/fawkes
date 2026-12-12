# Plan: ai-code-review posts its reviews (#2840)

The review engine imported `..prompts.loader` and `..integrations.sonarqube`, beyond the top-level `app` package, so
every review raised `ImportError` and SonarQube findings were always empty. The image copies `app/`, `prompts/` and
`integrations/` side by side into `/app`, so they are imported as top-level packages.

Also from #2840: the engine now reviews `test_coverage` (its prompt already existed), and the merge drops SonarQube
findings that repeat an AI comment, using `SonarQubeIntegration.deduplicate_with_ai_findings` (made a `staticmethod`;
it never used `self`).

## Verification Strategy

- Red: with the four `xfail` markers from #2705 removed, the two review tests failed with `ImportError`, the
  test-coverage test (rewritten to check the posted review, not the source text) and the dedup test failed on their
  assertions.
- Green: `32 passed`. The imports also resolve in the image's layout (`app/`, `prompts/`, `integrations/` copied into
  one directory, imported as `app.reviewer`).
