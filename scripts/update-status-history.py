#!/usr/bin/env python3
"""Keep the status page's history of nightly suite reports (#3417, step 5).

Files each new report from --incoming under --history/<YYYY-MM-DD>/, using the night its file name gives
(suite-<suite>-<environment>-<YYYYMMDD>T<HHMMSS>Z.json or golden-path-<plane>-validation-<YYYYMMDD>-<HHMMSS>.json),
removes night folders older than --keep-nights, and with --stage copies every kept report into one folder for
scripts/generate-platform-status.sh. Other files, and reports that are not valid JSON, are skipped.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import shutil
from pathlib import Path

NAME = re.compile(r"^(suite-.+|golden-path-.+-validation)-(\d{4})(\d{2})(\d{2})[T-]\d{6}Z?\.json$")
NIGHT = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def night_of(path: Path) -> str | None:
    """The night a report belongs to, from its name; None if it is not a report or not valid JSON."""
    match = NAME.match(path.name)
    if not match:
        return None
    try:
        json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None
    return f"{match[2]}-{match[3]}-{match[4]}"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--incoming", type=Path, required=True)
    parser.add_argument("--history", type=Path, required=True)
    parser.add_argument("--keep-nights", type=int, default=14)
    parser.add_argument("--today", default=dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d"))
    parser.add_argument("--stage", type=Path)
    args = parser.parse_args()

    incoming = sorted(args.incoming.iterdir()) if args.incoming.is_dir() else []
    for path in incoming:
        night = night_of(path) if path.is_file() else None
        if night is None:
            print(f"skipped {path.name}: not a suite or plane report")
            continue
        (args.history / night).mkdir(parents=True, exist_ok=True)
        shutil.copy2(path, args.history / night / path.name)

    oldest = dt.date.fromisoformat(args.today) - dt.timedelta(days=args.keep_nights - 1)
    kept = []
    for folder in sorted(args.history.iterdir()) if args.history.is_dir() else []:
        if not (folder.is_dir() and NIGHT.match(folder.name)):
            continue
        if dt.date.fromisoformat(folder.name) < oldest:
            shutil.rmtree(folder)
            print(f"removed {folder.name}")
        else:
            kept.append(folder)

    if args.stage:
        args.stage.mkdir(parents=True, exist_ok=True)
        for folder in kept:
            for path in sorted(folder.iterdir()):
                if NAME.match(path.name):
                    shutil.copy2(path, args.stage / path.name)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
