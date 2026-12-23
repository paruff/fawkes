# Spec: the local gates run in Claude Code cloud sessions

**Traces to:** [`intent.md`](intent.md) | **Plan:** [`plan.md`](plan.md)

**Status:** proposed by a collaborator, not yet approved by the owner. Nothing here is decided
until the Decisions table says so.

## Findings

Observed on 2026-12-23 in one fresh cloud session (Claude Code 2.1.357, `main` at `b39581e`).
Local and OpenCode sessions were not observed.

**F1. The gates do not run, and the agent is not told.**

- `pre-commit` is not in the container. `.claude/settings.json:78` runs
  `scripts/shift-left.sh doctor --quiet || true`; the shim fails at `shift-left.sh:57` with
  `pre-commit: command not found` on stderr, and the hook reports success with empty stdout.
- `.claude/settings.json:88` (`agent-gate`, the Stop hook) fails the same way with exit 1. Only
  exit 2 blocks a stop, so the gate never runs and never blocks.
- No git hook is installed in the fresh clone. Once `pre-commit` was installed, the doctor
  printed `FAIL D1` for `pre-commit`, `commit-msg`, `pre-push`, `post-checkout` and `post-merge`,
  and `FAIL D2 hook trivy: trivy is not installed`.
- With `make pre-commit-setup`, `pre-commit install-hooks` and trivy v0.77.0 (the version
  `security-and-terraform.yml` pins) in place, the doctor and `agent-gate` both exit 0. The first
  `install-hooks` took 2m23s and wrote 907M to `~/.cache/pre-commit`; a warm doctor takes 1s.

- A push fails twice more. The pre-push `pytest-unit` hook runs the system Python, which lacks
  the pinned plugins (`unknown hook 'pytest_bdd_apply_tag'`): `tests/hooks/run-unit-tests.sh`
  looks for `.venv`, not the `.venv-hooks` that `make hooks-env` builds (5.6s). It passed only
  after `eval "$(scripts/hooks-env.sh --print-path)"`. Then `artifact-chain` and `pr-size` failed
  with `cannot find merge-base with origin/main`: the clone is shallow and its `origin/main` was
  stale. `git fetch origin main`, which the hook's message names, fixed it.

**F2. Serena's shell and write tools are outside the guard hooks (security).**

- The guards match `Bash` and `Edit|Write` (`.claude/settings.json:40`, `:49`, `:64`).
  `.serena/project.yml:174` has `read_only: false`, so Serena exposes `execute_shell_command`,
  `create_text_file` and `replace_content` under `mcp__serena__*` names no matcher covers.
- Shown with a no-op command that runs no git: `true; SKIP=probe true` through Bash was denied by
  `deny-hook-bypass.sh`; `SKIP=probe true; echo ran` through `mcp__serena__execute_shell_command`
  ran and returned 0.
- By the same matchers, `claude-secret-scan.sh` and `claude-protected-path.sh` do not see Serena
  calls, and `agent-gate` finds agent-written files only from Write and Edit calls.
- Serena's instructions say to call `initial_instructions`, which `--context agent`
  (`.mcp.json:18`) excludes. The instruction cannot be followed.

**F3. `AGENTS.md` prescribes steps that cannot work in a cloud session.**

- §9's `gh project item-list` and `item-edit` fail (`unknown owner type`); the REST route answers
  `sessions are bound to their configured repositories`. `gh pr` and `gh issue` return
  `HTTP 403: GitHub GraphQL is not available`. `gh api repos/uFawkes/fawkes/...` and
  `gh run list` work.
- §2 requires three superpowers plugin skills. The session lists no superpowers skill.

**F4. Housekeeping.**

- Claude Code lists the 29 top-level skills in `.agents/skills/` and none of the 69 `SKILL.md`
  files nested under `chaos-testing`, `load-testing`, `observability-testing`,
  `platform-engineering` and `runtime-operations`.
- `.agents/memory/skill-log.md` has one placeholder row from 2026-06-08
  ([`skills-suite/spec.md`](../skills-suite/spec.md) already says nothing fills it in).
  `.agents/memory/plan.md` is dated 2026-06-08, names AWS EKS, and no file references it.

## Acceptance Criteria

| ID | Criterion (pass or fail) | Evidence | test_type |
| --- | --- | --- | --- |
| AC-1 | With `pre-commit` off PATH, the SessionStart command from `.claude/settings.json` prints the shim's error on stdout | `pytest tests/unit/test_claude_settings_hooks.py` in CI | unit |
| AC-2 | The trivy version `scripts/cloud-session-setup.sh` installs equals the `version:` in `security-and-terraform.yml` | `bats tests/bats/unit/test_cloud_session_setup.bats` in CI | unit |
| AC-3 | In a new cloud session whose environment runs the setup script, `scripts/shift-left.sh doctor --quiet` exits 0 with no output, and a commit with a bad subject is refused locally | the two command outputs, pasted in the PR | live-system |
| AC-3b | In the same session, `pre-commit run pytest-unit --hook-stage pre-push --all-files` passes with no `eval` first | the command output, pasted in the PR | live-system |
| AC-4 | `.serena/project.yml` sets `read_only: true` | `pytest tests/unit/test_serena_project_config.py` in CI | unit |
| AC-5 | In a new session, `mcp__serena__execute_shell_command` is absent or refuses, and `mcp__serena__find_symbol` still answers | both tool results, pasted in the PR | live-system |

The `AGENTS.md` note (F3) and the deletions (F4) have no criterion: a test that greps for a
sentence, or for a file's absence, cannot fail in a useful way. The owner's commit is the evidence.

## Decisions

All open. Proposals are the auditing agent's, made for a collaborator on 2026-12-23.

| ID | Question | Proposal | Decided by, when |
| --- | --- | --- | --- |
| D1 | Where does cloud setup live? | A repo script, `scripts/cloud-session-setup.sh`, that each person's cloud environment calls in one line. A script pasted into one person's environment is not shared or tested. | open (owner) |
| D2 | trivy in the cloud container: install, or `SHIFT_LEFT_ALLOW_MISSING=trivy`? | Install the CI-pinned version, so the hook runs. The variable is the smaller change and leaves CI as the only trivy run. | open (owner) |
| D2b | How does the pre-push unit-test hook find `.venv-hooks` in a cloud session? | `tests/hooks/run-unit-tests.sh` also tries `.venv-hooks`. The alternatives are a `.venv` link made by the setup script, or a line in `AGENTS.md` telling the agent to `eval` first. Only the `eval` route was run. | open (owner) |
| D3 | Serena: `read_only: true`, exclude only the shell tool, or accept and record in `KNOWN_LIMITATIONS.md`? | `read_only: true`. Claude Code and OpenCode keep their own edit tools, which the guards cover. It also changes OpenCode, which shares `.serena/project.yml`. | open (owner; security) |
| D4 | Cloud sessions and the superpowers skills: enable the plugin in project settings, or say §2's rules apply without it? | The note. Enabling a third-party plugin for every session is a supply-chain decision. | open (owner) |
| D5 | Delete `.agents/memory/skill-log.md` and `.agents/memory/plan.md`? | Delete both. | open (owner) |
| D6 | Are the 69 nested skills meant to be reachable from Claude Code? | No proposal: the intent is not known. | open (owner) |

## Not verified

- A cold run of the setup script as the platform runs it (as root, before the session starts),
  and whether `.git/hooks` and the 907M cache survive into the session and fit its disk allowance.
- That Claude Code adds SessionStart hook stdout to the model's context. AC-1 proves the text
  reaches stdout; only a new session shows the rest.
- Whether `read_only: true` removes Serena's editing tools from the tool list or makes them
  refuse (`serena/agent.py:1141` drops them from the active set).

## Known limitations

No entry in `docs/KNOWN_LIMITATIONS.md` covers agent harnesses; nothing here makes one worse.
