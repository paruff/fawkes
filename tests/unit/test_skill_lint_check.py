"""Tests for .agents/skills/_lint/check.py section detection."""

import ast
import importlib.util
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
_spec = importlib.util.spec_from_file_location("skill_check", ROOT / ".agents/skills/_lint/check.py")
if _spec is None or _spec.loader is None:
    raise ImportError("cannot load check.py")
skill_check = importlib.util.module_from_spec(_spec)
# check.py's dataclass resolves its string annotations through sys.modules (#3176).
sys.modules[_spec.name] = skill_check
_spec.loader.exec_module(skill_check)

PATH = Path(".agents/skills/demo/SKILL.md")


def process_errors(body: str) -> list[str]:
    return [e for e in skill_check.validate_body(body, {}, PATH) if "process" in e.lower()]


def test_two_numbered_steps_pass():
    assert process_errors("## Process\n\n1. one\n2. two\n") == []


def test_one_step_fails():
    assert any("at least 2" in e for e in process_errors("## Process\n\n1. only\n"))


def test_comment_inside_code_fence_does_not_end_the_section():
    body = "## Process\n\n1. one\n\n```yaml\n# a comment\nkey: v\n```\n\n2. two\n"
    assert process_errors(body) == []


def test_steps_inside_a_code_fence_do_not_count():
    body = "## Process\n\n```\n1. fake\n2. fake\n```\n"
    assert any("at least 2" in e for e in process_errors(body))


def test_next_real_heading_still_ends_the_section():
    body = "## Process\n\n1. one\n\n## Other\n\n2. not a process step\n"
    assert any("at least 2" in e for e in process_errors(body))


# --- parsing, allowlist, frontmatter and main() -------------------------------

GOOD_FM = {
    "name": "demo",
    "description": "Does the demo thing",
    "when_to_use": ["demoing"],
    "when_not_to_use": ["not demoing"],
    "inputs": {"x": {"type": "string"}},
    "outputs": {"y": {"type": "string"}},
    "escalation": "ask a human",
}
GOOD_BODY = "## Process\n\n1. one\n2. two\n"


def write_skill(root: Path, name: str, fm: dict | None, body: str = GOOD_BODY) -> Path:
    path = root / name / "SKILL.md"
    path.parent.mkdir(parents=True)
    head = "" if fm is None else "---\n" + "\n".join(_yaml_lines(fm)) + "\n---\n"
    path.write_text(head + body)
    return path


def _yaml_lines(fm: dict) -> list[str]:
    import yaml

    return yaml.safe_dump(fm, sort_keys=False).rstrip("\n").split("\n")


def fm_errors(**changes) -> list[str]:
    fm = {**GOOD_FM, **changes}
    return skill_check.validate_frontmatter(fm, Path("skills/demo/SKILL.md"))


def test_load_allowlist_missing_file_is_empty(tmp_path, monkeypatch):
    monkeypatch.setattr(skill_check, "ALLOWLIST_FILE", tmp_path / "nope.txt")
    assert skill_check.load_allowlist() == set()


def test_load_allowlist_skips_blank_and_comment_lines(tmp_path, monkeypatch):
    f = tmp_path / "allow.txt"
    f.write_text("# header\n\nalpha\n  beta  \n")
    monkeypatch.setattr(skill_check, "ALLOWLIST_FILE", f)
    assert skill_check.load_allowlist() == {"alpha", "beta"}


def test_parse_skill_file_splits_frontmatter_and_body(tmp_path):
    fm, body = skill_check.parse_skill_file(write_skill(tmp_path, "demo", GOOD_FM))
    assert fm["name"] == "demo" and "## Process" in body


def test_parse_skill_file_without_frontmatter(tmp_path):
    fm, body = skill_check.parse_skill_file(write_skill(tmp_path, "demo", None, "just text"))
    assert fm is None and body == "just text"


def test_parse_skill_file_reports_bad_yaml(tmp_path):
    p = tmp_path / "demo" / "SKILL.md"
    p.parent.mkdir()
    p.write_text("---\nkey: [unclosed\n---\nbody")
    fm, msg = skill_check.parse_skill_file(p)
    assert fm is None and "YAML parse error" in msg


def test_parse_skill_file_reports_unreadable_file(tmp_path):
    fm, msg = skill_check.parse_skill_file(tmp_path / "missing" / "SKILL.md")
    assert fm is None and "Failed to read file" in msg


def test_valid_frontmatter_has_no_errors():
    assert fm_errors() == []


def test_missing_frontmatter_is_an_error():
    assert skill_check.validate_frontmatter(None, Path("x/SKILL.md"))


def test_every_required_field_is_enforced():
    fm = {"name": "demo"}
    errors = skill_check.validate_frontmatter(fm, Path("skills/demo/SKILL.md"))
    for field in ("description", "when_to_use", "when_not_to_use", "inputs", "outputs", "escalation"):
        assert any(field in e for e in errors)


def test_name_rules():
    assert any("kebab-case" in e for e in fm_errors(name="Not_Kebab"))
    assert any("does not match directory" in e for e in fm_errors(name="other"))
    assert any("must be a string" in e for e in fm_errors(name=5))


def test_description_rules():
    assert any("160" in e for e in fm_errors(description="x" * 161))
    assert any("one sentence" in e for e in fm_errors(description="One. Two. Three"))
    assert any("must be a string" in e for e in fm_errors(description=5))


def test_trigger_lists_must_be_non_empty_lists_of_strings():
    for field in ("when_to_use", "when_not_to_use"):
        assert any("must be a list" in e for e in fm_errors(**{field: "text"}))
        assert any("at least 1" in e for e in fm_errors(**{field: []}))
        assert any("must be a string" in e for e in fm_errors(**{field: [1]}))


def test_inputs_outputs_and_escalation_types():
    assert any("object (dict) or list" in e for e in fm_errors(inputs="free text"))
    assert any("empty string" in e for e in fm_errors(inputs={"x": " "}))
    assert any("outputs" in e for e in fm_errors(outputs="free text"))
    assert any("escalation" in e for e in fm_errors(escalation=["a"]))


def test_body_rules():
    assert skill_check.validate_body("  \n", {}, PATH) == ["Body is empty"]
    assert any("500 lines" in e for e in skill_check.validate_body(GOOD_BODY + "x\n" * 500, {}, PATH))
    assert any("secret" in e for e in skill_check.validate_body(GOOD_BODY + "password: hunter2\n", {}, PATH))
    assert any("Missing 'process:'" in e for e in skill_check.validate_body("no section here", {}, PATH))


def test_check_skill_flags_allowlisted_skills(tmp_path):
    path = write_skill(tmp_path, "demo", None, "no section")
    result = skill_check.check_skill(path, {"demo"})
    assert not result.passed and result.is_allowlisted


def run_main(tmp_path, monkeypatch, allow: str) -> int:
    (tmp_path / "_lint").mkdir(exist_ok=True)
    allow_file = tmp_path / "_lint" / "allowlist.txt"
    allow_file.write_text(allow)
    monkeypatch.setattr(skill_check, "SKILLS_DIR", tmp_path)
    monkeypatch.setattr(skill_check, "ALLOWLIST_FILE", allow_file)
    try:
        skill_check.main()
    except SystemExit as e:
        return int(e.code or 0)
    return 0


def test_main_passes_when_only_allowlisted_skills_fail(tmp_path, monkeypatch, capsys):
    write_skill(tmp_path, "good", {**GOOD_FM, "name": "good"})
    write_skill(tmp_path, "old", None, "legacy")
    assert run_main(tmp_path, monkeypatch, "old\n") == 0
    assert "WARN: old" in capsys.readouterr().out


def test_main_fails_for_a_new_failing_skill(tmp_path, monkeypatch, capsys):
    write_skill(tmp_path, "bad", None, "legacy")
    assert run_main(tmp_path, monkeypatch, "") == 1
    assert "FAIL: bad" in capsys.readouterr().out


def test_main_fails_when_allowlist_names_a_removed_skill(tmp_path, monkeypatch, capsys):
    write_skill(tmp_path, "good", {**GOOD_FM, "name": "good"})
    assert run_main(tmp_path, monkeypatch, "ghost\n") == 1
    assert "removed skills" in capsys.readouterr().out


# --- pip pin rule ---------------------------------------------------------------


def pip_errors(body: str) -> list[str]:
    return [e for e in skill_check.validate_body(body, {}, PATH) if "pip install" in e]


def test_unpinned_pip_install_is_an_error():
    assert pip_errors(GOOD_BODY + "\n`pip install foo`\n")


def test_pinned_pip_install_passes():
    assert pip_errors(GOOD_BODY + "\n`pip install foo==1.2`\n") == []


def secret_errors(body: str) -> list[str]:
    return [e for e in skill_check.validate_body(body, {}, PATH) if "secret" in e.lower()]


def test_github_secrets_reference_is_not_flagged():
    """`${{ secrets.X }}` is the safe pattern the workflow skills teach (#2741 question 1)."""
    assert secret_errors("## Process\n\n1. a\n2. b\n\nSet `SECRET: ${{ secrets.MY_SECRET }}` in env.\n") == []


def test_fenced_example_is_not_flagged():
    assert secret_errors("## Process\n\n1. a\n2. b\n\n```\napi-key=new-value\n```\n") == []


def test_secret_outside_a_fence_is_still_flagged():
    body = "## Process\n\n1. a\n2. b\n\n```\nok: 1\n```\n\npassword: hunter2\n"
    assert secret_errors(body)


def test_other_expressions_are_still_flagged():
    assert secret_errors("## Process\n\n1. a\n2. b\n\ntoken: ${{ github.event.inputs.value }}\n")


def _evaluated_annotations(tree: ast.Module) -> list[ast.expr]:
    """Annotations Python evaluates when the module loads: signatures, and module- or class-level fields."""
    found: list[ast.expr] = []

    def visit(body: list[ast.stmt]) -> None:
        for node in body:
            if isinstance(node, ast.AnnAssign):
                found.append(node.annotation)
            elif isinstance(node, ast.ClassDef):
                visit(node.body)
            elif isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                a = node.args
                args = a.posonlyargs + a.args + a.kwonlyargs + [x for x in (a.vararg, a.kwarg) if x]
                found.extend(x.annotation for x in args if x.annotation)
                found.extend([node.returns] if node.returns else [])
                visit(node.body)  # nested defs and classes; a local `x: T` is never evaluated

    visit(tree.body)
    return found


@pytest.mark.parametrize("name", ["check.py", "check_router.py"])
def test_the_lint_loads_on_python_3_9(name):
    """macOS system Python is 3.9.6, where `dict | None` in a signature raised TypeError on import (#3176)."""
    tree = ast.parse((ROOT / ".agents/skills/_lint" / name).read_text(), feature_version=(3, 9))
    lazy = any(
        isinstance(n, ast.ImportFrom) and n.module == "__future__" and any(a.name == "annotations" for a in n.names)
        for n in tree.body
    )
    unions = [
        ast.unparse(ann)
        for ann in _evaluated_annotations(tree)
        if any(isinstance(n, ast.BinOp) and isinstance(n.op, ast.BitOr) for n in ast.walk(ann))
    ]
    assert lazy or not unions, f"{name}: `X | Y` annotations need Python 3.10 at import: {unions}"
