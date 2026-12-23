""".shellcheckrc holds only directives ShellCheck knows.

ShellCheck has no `severity` rc directive: it warns SC1107 for it, and with the pre-commit hook's
--severity=warning that warning fails every commit that changes a shell script. The hook passes the severity itself.
"""

from pathlib import Path

RC = Path(__file__).resolve().parents[2] / ".shellcheckrc"
KNOWN = {"disable", "enable", "external-sources", "extended-analysis", "shell", "source", "source-path"}


def test_shellcheckrc_uses_only_known_directives() -> None:
    keys = {
        line.split("=", 1)[0].strip()
        for line in RC.read_text().splitlines()
        if line.strip() and not line.lstrip().startswith("#")
    }
    assert keys <= KNOWN, keys - KNOWN
