# Skill Lint — Schema & Allowlist

## Canonical Skill Schema

Every `SKILL.md` **must** have:

### Frontmatter (required keys)

| key | type | rules |
|-----|------|-------|
| `name` | string | kebab-case, matches directory name |
| `description` | string | ≤ 160 chars, one sentence, no trailing period |
| `when_to_use` | list[str] | ≥ 1 trigger phrase |
| `when_not_to_use` | list[str] | ≥ 1 exclusion phrase |
| `inputs` | object \| list | typed fields (not free text) |
| `outputs` | object \| list | typed fields |
| `escalation` | string | behavior on invalid/ambiguous input |

### Body requirements

- `process:` section with **numbered steps (≥ 2)**
- ≤ 500 lines total
- No secrets (regex: `(?i)(password|token|secret|api[_-]?key)\s*[:=]`)
- No `pip install` without pinned version (`==` required; `-e`/`-r` exempt) — an error

## Allowlist

File: `allowlist.txt` — one skill name per line.

**Purpose**: Existing skills that predate the schema. They run in **warn mode**.

- New skills **must pass** without being listed.
- To graduate a skill: fix its `SKILL.md`, remove from `allowlist.txt`.
- If a skill is deleted, **also remove it from this file** (CI will fail otherwise).

## Running the checker

```bash
# From repo root
python .agents/skills/_lint/check.py
```

Exit codes:
- `0` — all new skills pass (allowlisted may warn)
- `1` — new skill failed OR removed skill still in allowlist

## Adding a new skill

1. Use `skill-creator` skill: `load skill-creator skill`
2. Or copy `_template/SKILL.template.md` to `.agents/skills/<name>/SKILL.md`
3. Fill all `TODO` fields
3. Run checker: `python .agents/skills/_lint/check.py`
4. Fix until `PASS`
5. Add to PR — CI will verify

## Router check

`python .agents/skills/_lint/check_router.py` verifies `skill-router` data: every routed skill has a `SKILL.md` or is subsumed by a parent, ambiguity `prefer` is in its pair, and each test-case phrase appears in the expected skill's `handles`. Runs in the Skill Lint workflow; tests in `tests/unit/test_skill_router_check.py`.

## Ratchet

A PR that changes a `SKILL.md` still listed in `allowlist.txt` fails the Skill Lint job: fix the skill and remove it from the list in the same PR. Strict mode (`TODO(strict)` in `skill-lint.yml`) turns on once the allowlist is empty (#2741).
