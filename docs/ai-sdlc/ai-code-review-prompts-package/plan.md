# Plan: make ai-code-review's prompts a package

Since #2884 the review engine imports `prompts.loader` as a top-level package. `prompts/` had no `__init__.py`, so a
repo-wide `pre-commit run mypy --all-files` saw `loader.py` under two module names ("loader" and "prompts.loader") and
failed. An `__init__.py` makes it a regular package, as `integrations/` already is.

## Verification Strategy

- Red: `pre-commit run mypy --all-files` on `main` failed with "Source file found twice under different module names".
- Green: the same run passes; ai-code-review suite `32 passed`.
