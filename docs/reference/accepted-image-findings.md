---
title: Accepted image findings
description: Owner-accepted high or critical findings in images running on AKS, read by scripts/aks-image-findings.sh
---

# Accepted image findings

High or critical findings in images running on `fawkes-dev-aks` that the owner has accepted for Beta
(AC-BETA-06, goal #3054, option C chosen 2026-12-15). Each row is one finding in one image tag. The
acceptance itself is a dated comment on #3054; this list is how `scripts/aks-image-findings.sh` reads it.

- An accepted finding is still printed by the script, marked `accepted until <review by>`. It does not fail
  the run until its review date has passed; after that it is marked `acceptance expired` and fails.
- Re-check each row by its review date (weekly unless the owner says otherwise). Move the date only with a
  new owner acceptance on #3054; when a newer image removes the finding, bump the image and delete the row.
- A row matches the image exactly as the pod runs it (`docker.io/` and `library/` are ignored), so a new
  tag needs a new row. A row the run did not see is reported, not silently dropped.
- Never use `.trivyignore` or a severity filter for this: those hide a finding instead of dating it.

| Image | Finding | Package | Accepted | Review by | Why |
| --- | --- | --- | --- | --- | --- |
| `docker.io/alpine/git:v2.56.1` | CVE-2026-119586 | sqlite-libs | 2026-12-17 | 2026-12-24 | Newest `alpine/git` tag; the fixed package (3.54.1-r1) is not in it yet. The pipeline steps that use it never call `sqlite3` (#3054, #3116) |
