# mypy baseline: services/devex-survey-automation — plan (#2227)

Second of the two directories left in `.mypy-baseline` (recorded at 42
errors on 2026-10-07; 34 left today). Three patterns:

- six models inherit from `Base = declarative_base()`, which mypy reads as a
  variable, not a type (`[valid-type]` + `Invalid base class` = 12 errors).
  Switch to the SQLAlchemy 2.0 `class Base(DeclarativeBase)`, as
  `services/insights` and `services/vsm` do.
- `integrations/mattermost.py` passed `mm_user.get("id")` (`Any | None`) to
  `create_direct_channel(user_id: str)` in two places. A user record without
  an id cannot receive a DM, so return `False` before the call instead of
  typing it away.
- `scripts/send-survey.py` declared `test_users: list = None`, which mypy
  reads as a list with a `None` default. `list[str] | None = None` says what
  the body already assumes (`', '.join(test_users)`).

Then delete the directory's line from `.mypy-baseline`. No hook setting
changes.

## Verification Strategy

- `mypy --ignore-missing-imports --explicit-package-bases` over the
  directory's `app/`, `integrations/` and `scripts/` files — before: 14
  errors; after: `Success: no issues found` for each of the three runs.
- `pre-commit run mypy --all-files` — must pass with the baseline line gone.
- `cd services/devex-survey-automation && pytest -q tests/unit` (requirements
  - requirements-dev in a throwaway venv) — 26 passed. The base-class swap is
  a runtime object, so these tests are its regression test; the two Mattermost
  guards cover a branch the existing tests do not reach (they are the fix
  itself, exercised by the service's error paths).
