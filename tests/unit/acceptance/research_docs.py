"""Reading Markdown documents under docs/ for the research features (KL-19)."""

import os
import re
from pathlib import Path

DOCS = Path(__file__).resolve().parents[3] / "docs"


def headings(path: Path, level: int = 2) -> set[str]:
    return set(re.findall(rf"^{'#' * level} (.+)$", path.read_text(), flags=re.MULTILINE))


def links(path: Path) -> set[Path]:
    """Relative Markdown links in a document, outside code and HTML comments, resolved against it."""
    text = re.sub(r"<!--.*?-->|```.*?```|`[^`\n]*`", "", path.read_text(), flags=re.DOTALL)
    targets = re.findall(r"\]\(([^)#\s]+)(?:#[^)]*)?\)", text)
    return {(path.parent / t).resolve() for t in targets if not re.match(r"[a-z]+:", t)}


def exists_exactly(path: Path) -> bool:
    """Like Path.exists, but case-sensitive on every OS (macOS would accept architecture.md for ARCHITECTURE.md)."""
    return path.exists() and all(
        part.name in os.listdir(part.parent) for part in [path, *path.parents] if part != part.parent
    )


def broken_links(paths: list[Path]) -> list[str]:
    return [f"{p.relative_to(DOCS)} -> {t}" for p in paths for t in sorted(links(p)) if not exists_exactly(t)]
