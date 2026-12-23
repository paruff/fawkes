# Plan: a dated acceptance list that aks-image-findings.sh reads

Traces to AC-BETA-06 (no high or critical finding in a deployed image, or a written owner acceptance), goal #3054,
epic #1805. The owner chose option C on 2026-12-15: a minimal base image where it helps, and a dated acceptance for
what has no fix, "kept as a file in the repo that the scan script reads, so an accepted finding is visible and
expires". The first acceptance is `sqlite-libs` CVE-2026-119586 in `alpine/git:v2.56.1` (#3054, 2026-12-17).

Change:

- `docs/reference/accepted-image-findings.md`: one table row per finding per image tag, with the date the owner
  accepted it, a review-by date and a reason that links the issue holding the acceptance. First row: the sqlite-libs
  entry, review by 2026-12-24 (weekly, as the acceptance says).
- `scripts/aks-image-findings.sh --accepted <file>` (default: that file) still prints every finding. One on the list
  is marked `accepted until <date>` and does not fail the run; after its review date it is marked
  `acceptance expired` and fails. A row the run did not see is reported on stderr. An unreadable list or a malformed
  row exits 2, never a silent pass.
- Not `.trivyignore` and not a severity filter: those remove the finding from the output, which #3054's
  constraints forbid.

Limits: a row matches one image tag exactly (`docker.io/` and `library/` ignored), so a bump needs a new owner
acceptance. Tekton task images only appear while a task pod exists, so a sweep with no pipeline running reports the
alpine/git row as not seen; that is shown, not hidden.

## One list (2026-12-23)

Golden-path acceptances were kept in `SECURITY.md`, which the script doesn't read, so it failed on findings the owner
had accepted. The owner chose one file. Changes:

- The `SECURITY.md` entries move to `docs/reference/accepted-image-findings.md`, one row per finding per image, with
  the same dates. `SECURITY.md` links to it.
- A row may leave out the image tag if it names the package version. Golden-path tags change on every build.
- A test compares the list with the ignore list inside `golden-path-pipeline.yaml`, in both directions.
- The sqlite-libs row is renewed to 2027-01-31 (owner, 2026-12-23), the review date of most golden-path rows.

## Three more acceptances (2026-12-23)

The first scan with one list found three findings with no fix to pick up. The owner accepted those that can't be reached,
until 2027-01-31. All three qualify; the list gives the reason for each: busybox in `alpine/git` (CVE-2026-124747),
promzard (CVE-2026-127109) and blakesmith/ar (GHSA-8r27-mm5g-38ww) in the Node.js golden path. The Tomcat finding from the
same scan is fixed, not accepted.

## The 0.4 rule in the script (2026-12-23)

The owner narrowed the 0.4 rule (#3554), so the script needs to judge by it. `--release-gate` blocks on high and critical
findings in images Fawkes builds and only on critical ones elsewhere, and leaves out images of finished pods. What does not
block is still printed and counted, because the release notes must give the number. Without the option nothing changes.
Run it while no pipeline is running, or its images count as running.

## Third-party criticals (2026-12-23)

The owner accepted the 16 critical findings in third-party images that no newer image clears, until 2027-01-31. The list
gives the evidence for each, and two carry a condition (ingress-nginx modules, Tekton's Git resolver). Chaos Mesh (#3623)
and kube-state-metrics (#3624) are removed or updated instead, not accepted.

The same day the owner accepted the setuptools finding in `beta-check-fawkes-path` until 2027-03-31, for the reason already
accepted for the Python golden path. The test service stays: #3204 and #2354 use it.

## Verification Strategy

```bash
uv run pytest tests/unit/test_aks_image_findings.py tests/unit/test_quality_gates_wiring.py -q
```

- Red first: the 10 new tests failed on `main` (`unknown argument: --accepted`, then no list file).
- Green: all 16 pass (accepted findings shown and passing, an unaccepted or expired one failing, matching by image,
  package and finding, Docker Hub names with and without `docker.io/`, unseen rows reported, malformed rows and a
  missing file exit 2, and the repo's own list is well formed).
- By hand with stub `kubectl` and `trivy` reporting the sqlite-libs finding: the line ends `accepted until 2026-12-24`
  and the run exits 0.
- Not run here: a live sweep of `fawkes-dev-aks` (this session cannot reach the cluster). That re-measure is the
  AC-BETA-06 evidence, still to do on #3054.
