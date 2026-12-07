# Intent: MyPy Baseline Burndown

## Problem Statement

The `.mypy-baseline` file contains 18 directories with 212 pre-existing type errors that are skipped by the mypy pre-commit hook. This represents significant technical debt that:
- Reduces confidence in type safety across the codebase
- Allows new type errors to accumulate in these directories
- Makes incremental type checking less effective

## Desired Outcome

Eliminate the mypy baseline entirely by fixing all type errors in all 18 directories, one directory per PR. The mypy check should then run across the entire `services/` and `extensions/` tree without skipping any directories.

## Scope

- **In scope**: All 18 directories listed in `.mypy-baseline` (services/ and extensions/ subdirectories)
- **Out of scope**: Test files, template files, infra/, platform/, charts/ (already type-checked or not Python)

## Success Metrics

- `.mypy-baseline` file is empty (only header comment remains)
- `python -m mypy --ignore-missing-imports --explicit-package-bases services/ extensions/` returns 0 errors
- No regression in existing test coverage

## Constraints

- One directory per PR (per AGENTS.md §8: "PRs over 400 lines are blocked by CI")
- Each PR must be independently verifiable
- No `type: ignore` suppressions without justification (use `# type: ignore[error-code]` with specific code)
- Follow existing patterns for SQLAlchemy, Pydantic, and external library type annotations
