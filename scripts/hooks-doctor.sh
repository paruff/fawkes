#!/usr/bin/env bash
# scripts/hooks-doctor.sh — are this clone's hooks installed and pinned, and which
# stage does each hook run at (#2730)? Offline; exits 1 on any problem.
# For the deeper shift-left check (stamps, CI parity) run `make doctor`.
# --skill-lint: only say whether the skill lint can run on this python3 (`make doctor` runs it).
set -euo pipefail
root="$(git rev-parse --show-toplevel)" || {
  echo "hooks-doctor: not in a git repository" >&2
  exit 1
}
# 0. The skill-lint hook runs check.py and check_router.py on the python3 on PATH (#3176). They
#    need PyYAML and must load on macOS system Python 3.9; say so here, not as a hook traceback.
skill_lint() {
  local py err f
  if [[ ! -f "$root/.agents/skills/_lint/check.py" ]]; then
    echo "ok       no skill lint in this repo"
    return 0
  fi
  if ! command -v python3 > /dev/null; then
    echo "CANNOT   skill lint cannot run: no python3 on PATH"
    return 1
  fi
  py="$(python3 -c 'import platform; print(platform.python_version())')"
  for f in check.py check_router.py; do
    # Load without running main(), as the hook's `python3 <file>` would load it.
    if ! err="$(cd "$root" && python3 -c 'import runpy, sys; runpy.run_path(sys.argv[1], run_name="probe")' \
      ".agents/skills/_lint/$f" 2>&1)"; then
      echo "CANNOT   skill lint cannot run on python3 $py: $f: $(tail -n 1 <<< "$err")"
      if [[ "$err" == *"No module named"* ]]; then
        echo "         run make hooks-env, then eval \"\$(scripts/hooks-env.sh --print-path)\""
      fi
      return 1
    fi
  done
  echo "ok       skill lint runs on python3 $py"
}
if [[ "${1:-}" == --skill-lint ]]; then
  skill_lint || exit 1
  exit 0
fi

cfg="$root/.pre-commit-config.yaml"
[[ -f "$cfg" ]] || {
  echo "hooks-doctor: $cfg is missing" >&2
  exit 1
}
hooks_dir="$(git -C "$root" rev-parse --path-format=absolute --git-path hooks)"
rc=0
skill_lint || rc=1

# 1. Every installed hook type has a hook file (default_install_hook_types).
types="$(
  python3 - "$cfg" << 'PY'
import sys, yaml
print(*(yaml.safe_load(open(sys.argv[1])).get("default_install_hook_types") or ["pre-commit"]))
PY
)"
for t in $types; do
  if [[ -x "$hooks_dir/$t" ]]; then
    echo "ok       $t hook installed"
  else
    echo "MISSING  $t hook not installed: run make pre-commit-setup"
    rc=1
  fi
done

# 2a. PATH tools a hook runs must match .hook-tools (a missing tool fails the hook itself).
if [[ -f "$root/.hook-tools" ]]; then
  while read -r tool want cmd; do
    [[ -z "$tool" || "$tool" == \#* ]] && continue
    if ! command -v "$tool" > /dev/null; then
      echo "absent   $tool not on PATH (its hook would fail)"
      rc=1
      continue
    fi
    got="$($cmd 2>&1 || true)"
    # Whole-token match, so v4.3.2 does not accept v4.3.20.
    want_re="$(printf '%s' "$want" | sed 's/\./\\./g')"
    if grep -Eq "(^|[^0-9A-Za-z.])${want_re}([^0-9A-Za-z.]|$)" <<< "$got"; then
      echo "ok       $tool $want"
    else
      echo "version drift: $tool wants $want, found: $(echo "$got" | head -1)"
      rc=1
    fi
  done < "$root/.hook-tools"
fi

# 2b. Every rev is a tag or SHA, every additional_dependency is pinned with ==.
#    Then the stage -> CI map, from the config and .shift-left.yml.
python3 - "$cfg" "$root/.shift-left.yml" "$root/.github/workflows" << 'PY' || rc=1
import glob, os, re, sys, yaml
ci_ids = {}
for wf in sorted(glob.glob(os.path.join(sys.argv[3], "*.yml"))):
    for m in re.finditer(r"pre-commit run ([\w.-]+)", open(wf).read()):
        ci_ids.setdefault(m.group(1), os.path.basename(wf))
cfg = yaml.safe_load(open(sys.argv[1]))
try:
    local_only = {h["id"]: h["reason"] for h in (yaml.safe_load(open(sys.argv[2])) or {}).get("local-only") or []}
except FileNotFoundError:
    local_only = {}
default_stages = cfg.get("default_stages") or ["pre-commit"]
bad, rows = 0, []
for repo in cfg.get("repos") or []:
    rev = str(repo.get("rev", ""))
    if repo.get("repo") not in ("local", "meta") and not re.fullmatch(r"v?\d[\w.\-]*|[0-9a-f]{40}", rev):
        print(f"not pinned: {repo['repo']} rev {rev!r} is not a tag or SHA"); bad = 1
    for h in repo.get("hooks") or []:
        for dep in h.get("additional_dependencies") or []:
            if "==" not in dep:
                print(f"not pinned: hook {h['id']} dependency {dep!r} needs =="); bad = 1
        stages = ",".join(h.get("stages") or default_stages)
        rows.append((h.get("alias") or h["id"], stages, "local only" if h["id"] in local_only else ci_ids.get(h["id"], "CI parity-checked")))
print(f"\n{'hook':32} {'stage':24} CI check")
for hid, stages, ci in rows:
    print(f"{hid:32} {stages:24} {ci}")
sys.exit(bad)
PY
[[ $rc -eq 0 ]] && echo "✅ hooks installed and pinned" || echo "❌ hooks-doctor found problems" >&2
exit "$rc"
