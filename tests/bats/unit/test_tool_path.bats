#!/usr/bin/env bats
# The tools a checkout installs for itself (.venv/bin, ~/.local/bin) must be found by
# scripts/shift-left.sh and scripts/preflight.sh even when the caller's PATH lacks them
# (a Claude Code tool shell, a minimal CI shell). No cluster is reached.

setup() {
  REPO_ROOT="${BATS_TEST_DIRNAME}/../../.."
  FAKE="${BATS_TEST_TMPDIR}/repo"
  mkdir -p "$FAKE/scripts/shift-left" "$FAKE/.venv/bin" "${BATS_TEST_TMPDIR}/home/.local/bin"
  git -C "$FAKE" init -q
  cp "$REPO_ROOT/scripts/shift-left.sh" "$FAKE/scripts/shift-left.sh"
  printf '#!/usr/bin/env bash\ncommand -v pre-commit\ncommand -v mkdocs\n' > "$FAKE/scripts/shift-left/probe.sh"
  printf '#!/usr/bin/env bash\n' > "$FAKE/.venv/bin/pre-commit"
  printf '#!/usr/bin/env bash\n' > "${BATS_TEST_TMPDIR}/home/.local/bin/mkdocs"
  chmod +x "$FAKE/scripts/shift-left/probe.sh" "$FAKE/.venv/bin/pre-commit" "${BATS_TEST_TMPDIR}/home/.local/bin/mkdocs"
}

@test "shift-left.sh puts the checkout's .venv/bin and ~/.local/bin on PATH for its tools" {
  cd "$FAKE"
  run env HOME="${BATS_TEST_TMPDIR}/home" PATH="/usr/bin:/bin" bash scripts/shift-left.sh probe
  [ "$status" -eq 0 ]
  [[ "$output" == *"$FAKE/.venv/bin/pre-commit"* ]]
  [[ "$output" == *"${BATS_TEST_TMPDIR}/home/.local/bin/mkdocs"* ]]
}

@test "preflight.sh finds pytest in the checkout's .venv/bin" {
  mkdir -p "$FAKE/bin-empty"
  printf '#!/usr/bin/env bash\nexit 0\n' > "$FAKE/.venv/bin/pytest"
  chmod +x "$FAKE/.venv/bin/pytest"
  cp "$REPO_ROOT/scripts/preflight.sh" "$FAKE/scripts/preflight.sh"
  for t in kubectl jq curl python3; do
    printf '#!/usr/bin/env bash\nexit 1\n' > "$FAKE/bin-empty/$t"
    chmod +x "$FAKE/bin-empty/$t"
  done
  cd "$FAKE"
  run env PATH="$FAKE/bin-empty:/usr/bin:/bin" bash scripts/preflight.sh --for test --cluster aks
  [[ "$output" == *"PASS  tool pytest"* ]]
}
