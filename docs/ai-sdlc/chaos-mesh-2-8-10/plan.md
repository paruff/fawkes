# Plan: Chaos Mesh chart 2.8.4 to 2.8.10, images kept on ghcr.io

Traces to AC-BETA-06 (no high or critical finding in a deployed image), goal #3054, epic #1805, under the
owner's approval of version bumps (2026-12-15).

Trivy (HIGH+CRITICAL, linux/amd64, 2026-12-15), `ghcr.io/chaos-mesh/...`:

| image | v2.8.4 findings (critical) | v2.8.10 findings (critical) |
|---|---|---|
| chaos-mesh | 53 (0) | 7 (3) |
| chaos-daemon | 235 (12) | 127 (11) |
| chaos-dashboard | 82 (4) | 16 (4) |
| total | 370 (16) | 150 (18) |

The 3 new criticals in `chaos-mesh` (CVE-2025-59359, -59360, -59361) are fixed in Chaos Mesh 2.7.3. The
binary reports its own version as a Go pseudo-version (`v0.0.0-20261215...`), which Trivy sorts below
2.7.3, so they are very likely false positives for a v2.8.10 build. That is an inference from the version
numbers, not something I confirmed upstream; check the advisory before relying on it. Remaining
findings go to the acceptance list if they have no fix (option C).

Chart 2.8.10 defaults `images.registry` to `cr.chaos-mesh.dev`; 2.8.4 used `ghcr.io`. The Application
sets `images.registry: ghcr.io` so the deployed images are the ones scanned. `helm template` of 2.8.10 with
that value renders `ghcr.io/chaos-mesh/{chaos-mesh,chaos-daemon,chaos-dashboard}:v2.8.10` and
`chaos-coredns:v0.2.8` (unchanged).

## Verification Strategy

- `tests/unit/test_chaos_mesh_version.py`: chart is 2.8.10 and `images.registry` is `ghcr.io`. Both written red first.
- `helm template` renders with the override (output above); CRDs are unchanged in kind, but check the
  Argo CD diff for CRD changes before syncing.
- After sync: controller, daemon and dashboard pods Ready; a chaos experiment in `platform/apps/chaos-mesh/experiments`
  still runs; `scripts/aks-image-findings.sh` shows the new counts.
