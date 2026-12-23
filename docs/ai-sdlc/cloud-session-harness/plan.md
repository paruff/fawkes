# Plan: the local gates run in Claude Code cloud sessions

**Traces to:** [`intent.md`](intent.md) → [`spec.md`](spec.md)

Nothing starts until the owner has answered the decision a batch names (spec, Decisions) and
opened its issue. Each batch is one issue and one PR, under 400 changed lines, five files or fewer.

## Changes

| Batch | What | Files | Needs first | Who | Issue |
| ----- | ---- | ----- | ----------- | --- | ----- |
| 1 | The SessionStart doctor's failure reaches the agent: add `2>&1` before `\|\| true` on `.claude/settings.json:78`. Nothing else on that line changes | `.claude/settings.json`, `tests/unit/test_claude_settings_hooks.py` (new) | owner's go-ahead (hook change) | `@builder` | to open |
| 2 | `scripts/cloud-session-setup.sh`: from the repo root, run `make pre-commit-setup`, `pre-commit install-hooks` and `make hooks-env`, then install trivy at the version `security-and-terraform.yml` pins, checked against the release's sha256 file | the script, `tests/bats/unit/test_cloud_session_setup.bats` (new), this plan's row | D1, D2, D2b | `@builder` | to open |
| 3 | Each person adds one line to their own cloud environment's setup script: `if [ -d fawkes ]; then bash fawkes/scripts/cloud-session-setup.sh; fi` | none in the repo | batch 2 merged | a person | none |
| 4 | Serena is read-only: `.serena/project.yml:174` becomes `read_only: true` | `.serena/project.yml`, `tests/unit/test_serena_project_config.py` (new) | D3 (security: human approval) | `@builder` | to open |
| 5 | `AGENTS.md` §9 says that in a cloud session `gh project`, `gh pr` and `gh issue` fail, to use `gh api repos/uFawkes/fawkes/...`, and to name the card for a person to move; §2 says what applies without superpowers | `AGENTS.md` | D4 | the owner only (`AGENTS.md` §6) | to open |
| 6 | Delete `.agents/memory/skill-log.md` and `.agents/memory/plan.md`; drop the skill-log row from `docs/ai-sdlc/skills-suite/spec.md` | those three | D5 | `@builder` | to open |

D6 (nested skills) has no batch until the owner says what they are for.

## Orchestration

- Batches 1, 2, 4 and 6 touch different files and can run in parallel. Batch 3 follows 2. Batch 5
  is never given to an agent.
- One agent per batch: `@builder` writes the test, sees it fail, then makes the change;
  `@verifier` reruns the batch's commands from a clean checkout; `/sdlc:ship` opens the draft PR.
- Stop and report, changing nothing more, when: the new test does not fail first, or fails for a
  reason other than the one written below; a file outside the batch's list needs a change; a guard
  hook or pre-commit hook blocks a step.
- Batch 2 is under `scripts/`, so its PR must edit this plan's batch 2 row (`AGENTS.md` §9).
- The commands in batch 2 were each run in a cloud container on 2026-12-23 and worked. The
  assembled script has not been run. Whatever D2b decides is part of batch 2 and adds one file at most.

## Verification Strategy

**Batch 1 (AC-1).** `pytest tests/unit/test_claude_settings_hooks.py`.

- The test reads the SessionStart command string from `.claude/settings.json`. It builds a
  temporary git repo holding copies of `scripts/shift-left.sh` and `.pre-commit-config.yaml`, and
  a temporary `bin` holding symlinks to `bash`, `git`, `python3` and `env` only. It runs the
  command with `env -i HOME=<tmp> PATH=<tmp bin> CLAUDE_PROJECT_DIR=<tmp repo>` and asserts that
  stdout contains `pre-commit` and that the exit code is 0.
- Red first: stdout is empty. Measured on 2026-12-23 with exactly this arrangement: the current
  command gave `stdout=[]`; the command with `2>&1` gave
  `stdout=[.../scripts/shift-left.sh: line 57: pre-commit: command not found ...]`.
- Also run `pytest tests/unit/test_claude_settings_permissions.py`: still passes (hooks kept).

**Batch 2 (AC-2).** `bats tests/bats/unit/test_cloud_session_setup.bats`.

- Asserts that the script exists, is executable, starts with `set -euo pipefail`, and that the
  trivy version it installs is read from, or equal to, the `version: v…` line of
  `.github/workflows/security-and-terraform.yml`. It downloads nothing.
- Red first: the script does not exist.
- `pre-commit run shellcheck --files scripts/cloud-session-setup.sh` and
  `pre-commit run shfmt --files scripts/cloud-session-setup.sh` pass.

**Batch 3 (AC-3, AC-3b), by a person, in a new cloud session after the environment change.**

```bash
bash scripts/shift-left.sh doctor --quiet; echo "exit=$?"
git commit --allow-empty -m "bad subject"
pre-commit run pytest-unit --hook-stage pre-push --all-files
```

- Pass: the first prints only `exit=0`; the second is refused by the commit-msg hook; the third
  passes. Baseline for the third on 2026-12-23: `9 errors`, `unknown hook 'pytest_bdd_apply_tag'`.
- Baseline on 2026-12-23, before any setup: `pre-commit: command not found`, `exit=1`.

**Batch 4 (AC-4, AC-5).** `pytest tests/unit/test_serena_project_config.py`.

- Asserts `yaml.safe_load` of `.serena/project.yml` has `read_only` equal to `True`.
- Red first: it is `False`.
- AC-5, by a person or `@verifier` in a new session: call `mcp__serena__execute_shell_command`
  with `echo x` (pass: the tool is absent or refuses) and `mcp__serena__find_symbol` on any Python
  symbol (pass: it answers). Baseline on 2026-12-23: the shell tool ran and returned 0.
- Repeat AC-5 in an OpenCode session: it shares the file.

**Batches 5 and 6.** No test (spec, Acceptance Criteria). `pre-commit run --all-files` passes;
for batch 6, `grep -rn "skill-log\|memory/plan.md" docs .agents scripts` prints nothing.

## Needs the owner before it starts

Every batch: decisions D1 to D5 and the issues. Batch 1 changes a hook and batch 4 changes a
security setting, so both need human approval of the PR. Batch 5 is the owner's own edit. No
workflow, Argo CD `Application`, RBAC, provider or chart is touched.
