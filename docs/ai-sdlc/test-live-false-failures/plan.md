# Plan: make `test-live` trustworthy, then use it as the release gate

# 2724. The first full `make test-live` run on `fawkes-dev-aks` reported failures that were not defects

- Portal plane: optional checks (GitHub OAuth secret, templates) logged WARN but `record_test` counted every
  non-PASS as a failure. WARN now only logs; FAIL counts.
- Devsecops plane: the same WARN bug, plus two checks for the retired BDD feature files (KL-19). Removed.
- Registry plane: the credential pre-check failed although `docker login` already worked. It now accepts an existing
  login. It also deletes the `fawkes-registry-check` GHCR package after the check (GHCR refuses to delete a package's last
  tagged version, so the whole package goes); without a `gh` token with `delete:packages` it warns.
- Smoke: three tests checked the legacy `infra/kubernetes` bootstrap (`mcp-k8s-server`, `fawkes-*` quota) that AKS
  does not deploy. They skip with a stated reason when it is absent.
- platform-e2e "timeout at 280s" was the caller's tool timeout; the script's own limit is 20 minutes and a full run
  took 4m52s.
- Release gate: documented in `docs/DEPLOYMENT_STRATEGY.md`. A scheduled workflow is left for a maintainer.

## Verification Strategy

- Before: portal and devsecops planes FAILED on WARN-only results; smoke had 3 failed.
- After, against `fawkes-dev-aks`: `make validate-plane-portal` 14 passed 0 failed, `validate-plane-devsecops`
  16 passed 0 failed, `validate-plane-registry` 4 passed 0 failed, `pytest tests/smoke -m smoke` 65 passed,
  3 skipped, 2 xfailed. Real PipelineRuns: 3 passed every gate, including `gitops-promote`.
- Registry cleanup, with `delete:packages`: the plane test passes 5 checks including the package delete, and the
  package then returns 404.

## Release gate decision (#2724)

The gate is `make test-live-lan`: the cluster and Argo CD smoke tests that hold on any k3s, run against kube
context `k3s-lan` (no Azure credential). `make test-live` stays as the wider AKS run, not the gate.

- First run on `k3s-lan`: 16 passed, 3 skipped, 1 failed. The failure was real: Application `python-fawkes-path` was
  OutOfSync because the ingress-nginx admission webhook rejected its Ingress (CA mismatch at first install; Argo CD
  used its 5 retries on 2026-11-27 and stopped). The CA matches now. A re-sync through Argo CD (operation patch, no
  manual apply) brought it to Synced and Healthy; the gate then passed: 17 passed, 3 skipped, exit 0.

## Enforcement workflow (owner-approved)

`.github/workflows/release-gate-lan.yml` runs `scripts/test-live-lan.sh` (what `make test-live-lan` calls) daily and
on demand on the NAS runner (`fawkes-lan`), with a base64 kubeconfig in `LAN_K3S_KUBECONFIG` (context `k3s-lan`).
The NAS has python3 but no make or kubectl, so the workflow installs a pinned, checksummed kubectl. No
`pull_request` trigger (ADR-041). Not done: creating the secret, and making `release-please` wait for a green run;
that stays ungated until the gate has run green, because gating it now would block every release.

## Verification Strategy (workflow)

- YAML parses, actions are SHA-pinned, `timeout-minutes` and minimal `permissions` are set.
- `make test-live-lan` through the script: 17 passed, 3 skipped, exit 0 on `k3s-lan`.
- Runner `nas` is online with labels `self-hosted,Linux,X64,fawkes-lan`.

## First CI run of the gate

Dispatch run 47687076189 passed the kubeconfig step and failed installing test dependencies: the runner image has
no `python3-venv`. The owner asked that the runner do everything inside its container. The runner image
(`docs/runbooks/nas-runner/Dockerfile`) now carries `make`, `python3-pytest` and `python3-yaml` beside the kubectl it
already had, and the workflow installs nothing per run. The runner container still has no Docker socket
(`tests/unit/test_nas_runner.py`, extended to cover this workflow).

Needed from the owner: rebuild the runner image on the NAS (README), then dispatch the workflow again.

## Verification Strategy (image)

- `pytest tests/unit/test_nas_runner.py`: 6 passed (triggers, labels, no per-run installs, pinned images, no socket).
- After the rebuild, the dispatched run must be green; then `release-please` can be made to wait on it.

## Release-please waits on the gate

After the runner image was rebuilt, dispatch run 47689432026 of `release-gate-lan` passed (17 smoke tests). The
`release-please` workflow now has a `gate` job that fails unless the latest completed `release-gate-lan` run on `main`
succeeded within 36 hours, and `release-please` needs it. So no release PR or tag is created while the gate is red,
stale (the gate runs daily) or has never run.

## Verification Strategy (release-please gate)

- YAML parses; the check reads the latest completed run on `main`: success, minutes old at the time of writing.
- A red or stale gate fails the `gate` job, which skips `release-please` (jobs that need it do not run).

## Verification Strategy (portal sign-in Secret)

- `validate-plane-portal.sh` checked `backstage-oauth-credentials`, which Backstage doesn't read. It now checks
  `backstage-github-oauth` (keys `clientID` and `clientSecret`), and a missing one fails on AKS and warns elsewhere.
- `tests/bats/unit/test_validate_plane_portal_oauth.bats`, red first (4 failed), covers both names, AKS and an empty key.
