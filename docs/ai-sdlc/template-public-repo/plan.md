# Plan: python-service publishes a public repo (#2354)

The shared pipeline's `fetch-source` clones anonymously, so a private repo fails the first task.
Owner decision (2026-12-03): public, matching `python-fawkes-path` and `java-fawkes-path`.
Only `python-service` changes, the one template wired to the pipeline; the others follow when
they get a webhook. Every service scaffolded from it is public by default.

## Verification Strategy

- `tests/unit/test_template_repo_visibility.py`: red (KeyError) before, green after.
- Existing publish-input and webhook template tests still pass.
- Live: the PipelineRun for `scaffold-check-fawkes-path` got past `fetch-source` once the repo was made public.
