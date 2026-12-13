# Plan: one check that says how k3s-lan is doing (#2955)

`release-gate-lan.yml` went straight to the smoke tests, and `test_cluster_has_nodes` fails on any
NotReady node. A NUC or Mac off for the night therefore looked exactly like a broken cluster, and a
gate that could not reach the API looked like a test failure.

`scripts/check-lan-cluster.sh` answers the question in one word with its own exit code: **healthy**
(0), **degraded** (1), **unreachable** (2). It is read-only and prints no API address and no
kubeconfig — only the context name, node names and application names.

- `kubectl get --raw /readyz` decides reachable or not. A timeout or a missing context is
  `unreachable`, never a pass.
- A NotReady node tainted `fawkes.io/intermittent` is a `warn` (it is allowed to sleep); a NotReady
  node without the taint is a `fail` naming the fix.
- An Argo CD application whose health is `Degraded` is a `fail`.

`make check-lan-cluster` runs it locally, and the LAN gate runs it as a step of its own before the
smoke tests, so a cluster that is down or degraded fails on a named line instead of inside a test.
Repairing the cluster is out of scope, per the issue.

## Verification Strategy

```bash
bats tests/bats/unit/test_check_lan_cluster.bats
pre-commit run shellcheck --files scripts/check-lan-cluster.sh
```

- Red first: the bats file with the script absent → all five tests fail with code 127
  (`Command not found`).
- After the script: `1..5`, all `ok` — every node and app healthy (0), an always-on node NotReady
  (1), only the intermittent node NotReady (0 with a `warn` line), a `Degraded` application (1), and
  an API timeout (2, with the stubbed address `10.0.0.5` absent from the output).
- `make -n check-lan-cluster` prints the call the workflow makes. shellcheck and shfmt pass.
- The bats file stubs `kubectl`, so no cluster was reached. The intermittent taint is the one
  `join-colima-worker.sh` sets with `INTERMITTENT=true`, so the stop rule did not fire.
