#!/usr/bin/env bats
# .agents/skills/_lint/hook.sh: the allowlist ratchet applies to staged files only,
# so `pre-commit run skill-lint --all-files` passes on a clean main (#2900).

bats_require_minimum_version 1.5.0

setup() {
  REPO="${BATS_TEST_TMPDIR}/repo"
  HOOK="${REPO}/.agents/skills/_lint/hook.sh"
  SKILL=".agents/skills/listed/SKILL.md"
  mkdir -p "${REPO}/.agents/skills/_lint" "${REPO}/.agents/skills/listed"
  cp "${BATS_TEST_DIRNAME}/../../../.agents/skills/_lint/hook.sh" "$HOOK"
  chmod +x "$HOOK"
  printf 'listed\n' > "${REPO}/.agents/skills/_lint/allowlist.txt"
  printf -- '---\nname: listed\n---\n' > "${REPO}/${SKILL}"

  # python3 stands in for check_router.py and check.py, which are tested elsewhere;
  # the log proves they still run.
  mkdir -p "${BATS_TEST_TMPDIR}/bin"
  cat > "${BATS_TEST_TMPDIR}/bin/python3" << 'STUB'
#!/usr/bin/env bash
echo "$*" >> "${BATS_TEST_TMPDIR}/python.log"
STUB
  chmod +x "${BATS_TEST_TMPDIR}/bin/python3"
  export PATH="${BATS_TEST_TMPDIR}/bin:${PATH}"
  export REPO HOOK SKILL

  git -C "$REPO" init -q
  git -C "$REPO" -c user.email=t@example.com -c user.name=t add -A
  git -C "$REPO" -c user.email=t@example.com -c user.name=t commit -qm setup
}

@test "a staged change to an allowlisted skill fails" {
  printf 'changed\n' >> "${REPO}/${SKILL}"
  git -C "$REPO" add "$SKILL"
  run bash -c 'cd "$REPO" && "$HOOK" "$SKILL"'
  [ "$status" -eq 1 ]
  [[ "$output" == *"listed is on the skill-lint allowlist"* ]]
}

@test "--all-files (nothing staged) passes and still runs both checks" {
  run bash -c 'cd "$REPO" && "$HOOK" "$SKILL"'
  [ "$status" -eq 0 ]
  grep -q "check_router.py" "${BATS_TEST_TMPDIR}/python.log"
  grep -q "check.py" "${BATS_TEST_TMPDIR}/python.log"
}
