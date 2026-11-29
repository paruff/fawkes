"""One uFawkesPipe release everywhere, and report-only scans stay report-only."""

import re
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
PIPE_SHA = "719fa67c77cfedaeafacab591ebad551f46f4206"  # v3.0.0
CALLERS = [
    path
    for pattern in (".github/workflows/*.yml", "templates/*/skeleton/.github/workflows/*.yml")
    for path in sorted(ROOT.glob(pattern))
]
PIPE_USE = re.compile(r"paruff/ufawkespipe/\.github/workflows/[\w-]+\.yml@(\w+)", re.IGNORECASE)


def test_every_call_uses_the_same_release() -> None:
    wrong = {str(p.relative_to(ROOT)) for p in CALLERS for sha in PIPE_USE.findall(p.read_text()) if sha != PIPE_SHA}
    assert not wrong
    docs = (ROOT / "docs" / "security-plane" / "quick-start.md").read_text()
    assert set(PIPE_USE.findall(docs)) == {PIPE_SHA}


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
