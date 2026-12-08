# Plan: k3s-lan as a usable dev-test cluster

Issue: [#2903](https://github.com/paruff/fawkes/issues/2903) (consolidates #2770, #2351, #1922). Status, topology and the
full action list live in the issue. This plan records what each PR changes and how it is verified.

## Join a Mac as a colima worker

`scripts/homelab/join-colima-worker.sh` makes a Mac a `k3s-lan` worker: a colima profile with containerd and bridged
networking, plus a k3s agent pinned to the server's version on `col0`. Colima's built-in `kubernetes` stays off, because
it would start a separate cluster. The join token travels over stdin into a root-only file, never through argv. The
`fawkes.io/intermittent` taint is opt-in (`INTERMITTENT=true`) for machines that power down. A login item restarts the
profile after a reboot.

## Verification Strategy

- `tests/bats/unit/test_join_colima_worker.bats`: written first and red (script missing), green now. Covers the
  required variables, profile flags, agent flags, the opt-in taint, the token never in argv or output, an already
  running agent not reinstalled, and the login item. A mutation (the token passed in argv) turns the token test red.
- Real run on the mbp18 `lan` profile: agent already running, so the install was skipped; the login item was
  rewritten (`plutil -lint` OK); `colima-lan` stayed `Ready`.
- First fresh join: the mbp13. `kubectl --context k3s-lan get nodes` shows it `Ready` at the server's version.
- Workloads on `ghcr.io/paruff/*` images pin `kubernetes.io/arch: amd64` (ADR-041):
  `tests/unit/test_amd64_images_pinned.py`, written first and red for `smart-alerting`, `space-metrics`, `nps` and
  `ai-code-review`. On k3s-lan, after sync, no `smart-alerting` or `space-metrics` pod is scheduled on
  `lima-k3s-server`, and `release-gate-lan` runs green.
