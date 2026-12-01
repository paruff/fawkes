"""Guard: nothing under templates/ points at Harbor or a Jenkinsfile (registry is GHCR, CI is Tekton)."""

from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
BANNED = ("harbor.fawkes.local", "Jenkinsfile")


def test_templates_name_no_harbor_or_jenkinsfile() -> None:
    hits = []
    for path in sorted((REPO_ROOT / "templates").rglob("*")):
        if not path.is_file():
            continue
        text = path.read_text(errors="replace")
        hits += [f"{path.relative_to(REPO_ROOT)}: {b}" for b in BANNED if b in text or b in path.name]
    assert not hits, "legacy references under templates/:\n" + "\n".join(hits)
