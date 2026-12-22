"""One uFawkesPipe release everywhere, and report-only scans stay report-only."""

import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
PIPE_SHA = "a16b0d5d1c92caec89decc179d5d1b6aa640539b"  # v3.1.1
CALLERS = [
    path
    for pattern in (".github/workflows/*.yml", "templates/*/skeleton/.github/workflows/*.yml")
    for path in sorted(ROOT.glob(pattern))
]
PIPE_USE = re.compile(r"ufawkes/ufawkespipe/\.github/workflows/[\w-]+\.yml@(\w+)", re.IGNORECASE)
# uFawkesPipe moved to the uFawkes org on 2026-12-22. GitHub redirects git, but not a reusable workflow
# call: a caller that still names paruff fails to start, with no jobs (code-quality, dependency-review).
OLD_OWNER = re.compile(r"paruff/ufawkespipe/\.github/workflows/", re.IGNORECASE)


def test_every_call_uses_the_same_release() -> None:
    wrong = {str(p.relative_to(ROOT)) for p in CALLERS for sha in PIPE_USE.findall(p.read_text()) if sha != PIPE_SHA}
    assert not wrong
    docs = (ROOT / "docs" / "security-plane" / "quick-start.md").read_text()
    assert set(PIPE_USE.findall(docs)) == {PIPE_SHA}


def test_no_call_names_the_old_owner() -> None:
    docs = ROOT / "docs" / "security-plane" / "quick-start.md"
    stale = {str(p.relative_to(ROOT)) for p in [*CALLERS, docs] if OLD_OWNER.search(p.read_text())}
    assert not stale


def test_template_vulnerability_scans_stay_report_only() -> None:
    # Since v3.0.0 fail-on-critical (default true) gates the filesystem scan, at every listed severity.
    jobs = [
        job
        for path in ROOT.glob("templates/*/skeleton/.github/workflows/security.yml")
        for job in yaml.safe_load(path.read_text())["jobs"].values()
        if job.get("with", {}).get("scan-type") == "vulnerabilities"
    ]
    assert len(jobs) >= 3
    assert all(job["with"].get("fail-on-critical") is False for job in jobs)
