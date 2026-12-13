# Plan: verification planes wait for a port-forward instead of sleeping 3 seconds (#2989)

From #2559. Three checks started `kubectl port-forward` and slept a fixed 3 seconds. A slow API server
makes a healthy service look unreachable, which turns the nightly golden-path run red for no reason.
`scripts/lib/wait-for-http.sh` (#2557) already exists and the devex plane and two observability checks use it.

- `validate-golden-path-observability.sh`: Prometheus waits on `http://localhost:9090/-/ready`, the
  collector health check on `http://localhost:13133`.
- `validate-golden-path-security.sh`: sources the helper (as the devex plane does) and smart-alerting waits
  on `http://localhost:18080/health`.
- The `sleep 5` that gives traces time to arrive stays.
- Both scripts now run `main` only when executed, not when sourced, the way the gitops plane does, so a test
  can source them.

A check's verdict does not change: a service that never answers still fails its check, because the wait
gives up after 20 seconds and the request that follows fails as before.

Done after #2953 closed (two scheduled runs in a row on 2026-12-12 and 2026-12-13), since those runs were
the Alpha evidence and the planes must not change while they are.

## Verification Strategy

```bash
! grep -nE '^[[:space:]]*sleep 3$' scripts/validate-golden-path-*.sh
bats tests/bats/unit/test_planes_wait_for_port_forward.bats
shellcheck -x scripts/validate-golden-path-observability.sh scripts/validate-golden-path-security.sh
```

- Red first: with the three `sleep 3` lines in place, the three "answers on its fifth try" tests and the
  static check fail; the three "never answers" tests pass both before and after, so no verdict moved.
- The bats file stubs `kubectl`, `curl` and `sleep`. `curl` refuses the first four connections, then answers
  like the real service; `UP_AFTER=9999` is a service that never comes up.
- The scripts still run when executed: `scripts/validate-golden-path-*.sh --help` prints usage.
