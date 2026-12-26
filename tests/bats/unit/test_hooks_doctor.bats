#!/usr/bin/env bats
# `make doctor` and scripts/hooks-doctor.sh report when the skill lint cannot run on this
# python3 (#3176): macOS system Python 3.9 failed on `dict | None`, and a python3 without
# PyYAML fails on import, so the skill-lint hook failed with a traceback instead.

bats_require_minimum_version 1.5.0

setup() {
  REPO_ROOT="${BATS_TEST_DIRNAME}/../../.."
  FAKE="${BATS_TEST_TMPDIR}/repo"
  mkdir -p "$FAKE/scripts/shift-left" "$FAKE/.agents/skills/_lint" "${BATS_TEST_TMPDIR}/bin"
  git -C "$FAKE" init -q
  cp "$REPO_ROOT/scripts/hooks-doctor.sh" "$REPO_ROOT/scripts/shift-left.sh" "$FAKE/scripts/"
  cp "$REPO_ROOT"/.agents/skills/_lint/check.py "$REPO_ROOT"/.agents/skills/_lint/check_router.py \
    "$FAKE/.agents/skills/_lint/"
  # A local doctor tool, so shift-left.sh runs it instead of the pinned uFawkesPipe clone.
  printf '#!/usr/bin/env bash\necho "shift-left doctor ran"\n' > "$FAKE/scripts/shift-left/doctor.sh"
  chmod +x "$FAKE/scripts/shift-left/doctor.sh"
  REAL_PY="$(command -v python3)"
  export FAKE REAL_PY
}

# A python3 without site-packages: no PyYAML, as on a fresh macOS system Python.
python3_without_yaml() {
  printf '#!/usr/bin/env bash\nexec "%s" -S "$@"\n' "$REAL_PY" > "${BATS_TEST_TMPDIR}/bin/python3"
  chmod +x "${BATS_TEST_TMPDIR}/bin/python3"
  export PATH="${BATS_TEST_TMPDIR}/bin:${PATH}"
}

@test "hooks-doctor --skill-lint says ok when check.py and check_router.py import" {
  cd "$FAKE"
  run bash scripts/hooks-doctor.sh --skill-lint
  [ "$status" -eq 0 ]
  [[ "$output" == *"ok       skill lint runs on python3"* ]]
}

@test "hooks-doctor --skill-lint reports a python3 without PyYAML and how to fix it" {
  python3_without_yaml
  cd "$FAKE"
  run bash scripts/hooks-doctor.sh --skill-lint
  [ "$status" -eq 1 ]
  [[ "$output" == *"skill lint cannot run on python3"* ]]
  [[ "$output" == *"No module named 'yaml'"* ]]
  [[ "$output" == *"make hooks-env"* ]]
}

@test "hooks-doctor --skill-lint reports the error a lint module raises on import" {
  # What Python 3.9 raised on `dict | None` before check.py had `from __future__ import annotations`.
  printf 'raise TypeError("unsupported operand type(s) for |: %s")\n' "'type' and 'NoneType'" \
    > "$FAKE/.agents/skills/_lint/check.py"
  cd "$FAKE"
  run bash scripts/hooks-doctor.sh --skill-lint
  [ "$status" -eq 1 ]
  [[ "$output" == *"check.py: TypeError: unsupported operand type(s) for |"* ]]
}

@test "make doctor (shift-left.sh doctor) reports the skill lint, runs the doctor and fails" {
  python3_without_yaml
  cd "$FAKE"
  run bash scripts/shift-left.sh doctor
  [ "$status" -eq 1 ]
  [[ "$output" == *"skill lint cannot run on python3"* ]]
  [[ "$output" == *"shift-left doctor ran"* ]]
}

@test "make doctor passes through the doctor's own result when the skill lint can run" {
  cd "$FAKE"
  run bash scripts/shift-left.sh doctor
  [ "$status" -eq 0 ]
  [[ "$output" == *"ok       skill lint runs on python3"* ]]
  [[ "$output" == *"shift-left doctor ran"* ]]
}

@test "hooks-doctor --skill-lint passes in a repo with no skill lint" {
  rm -r "$FAKE/.agents"
  cd "$FAKE"
  run bash scripts/hooks-doctor.sh --skill-lint
  [ "$status" -eq 0 ]
  [[ "$output" == *"ok       no skill lint in this repo"* ]]
}
