# Plan: a scaffolded service gets the vulnerability scan when its repo is private

Traces to AC-BETA-06 (goal #3054 lists "#2519 closed: a scaffolded service gets the scan") and epic #1805.
Issue #2519: Backstage's `publish:github` creates a private repository, and each template's
`skeleton/.github/workflows/security.yml` ran the `vulnerabilities` job only for a public repository, because its
results went only to code scanning. So the adopter's first service from the portal got no vulnerability scan.

Change, the same in the Python, Node.js and Java templates:

- Keep the public-repo job as it is (uploads to code scanning).
- Add `vulnerabilities-private`, run only for a private repository, with `upload-sarif: false`. The pinned
  uFawkesPipe workflow (v3.1.1, `a16b0d5d`) always prints the Trivy findings table in the job log and uploads SARIF
  only when `upload-sarif` is true, so the findings are readable without code scanning, as the secrets job already
  does. Both jobs stay report-only (`fail-on-critical: false`).
- Two jobs with plain `if:` conditions, not one job with `upload-sarif: ${{ ... }}`: the skeleton goes through
  Backstage's `fetch:template`, which would render a `${{ }}` expression itself. No skeleton workflow uses one today.

Not changed: repositories stay private by default, and the uFawkesPipe pin stays.

## Verification Strategy

```bash
uv run pytest tests/unit/test_template_vulnerability_scan.py tests/unit/test_ufawkespipe_pins.py -q
```

- Red first: 2 of the 5 new tests failed on `main` (no scan for a private repository, so the two scans could not
  match).
- Green: all pass, with `test_ufawkespipe_pins.py` (one pin, scans stay report-only) and
  `test_security_plane_wiring.py` still green.
- The three `security.yml` files are byte-identical (a test checks it).
- Still needed for #2519's last exit criterion, not possible from this session: one run in a private test
  repository scaffolded from a template, showing the `Vulnerabilities (private repo)` job and its findings table.
