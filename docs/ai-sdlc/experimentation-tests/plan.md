# Plan: experimentation service tests

The per-service coverage table (`scripts/coverage-services.sh`) showed experimentation at 49%: only the admin token
check was tested, while the statistics that declare a winner and the sticky, weighted variant assignment had none.
A wrong z-test or an assignment that reshuffles users would corrupt every experiment without a visible failure.

Change (tests only, no production code):
- `test_statistical_analysis.py`: the z-test against a hand calculation (10% vs 15% on 1000 each), degenerate inputs,
  per-variant stats, and each branch of the recommendation text.
- `test_experiment_manager.py`: lifecycle rules, assignment stickiness, weighted split and traffic share over 2000
  users, tracked-metric conversion counting, on in-memory SQLite. The real metrics collector registers global
  Prometheus counters, so a recording fake stands in.
- `test_api.py`: admin gating on every write, open reads, 404 mapping, and a create-to-stats flow.

Found, not fixed (tests-only change): `POST /experiments` with allocations that do not sum to 1 raises an uncaught
`ValueError` from the manager, which the API returns as a 500 rather than a 422. The manager-level test pins the
rule; the API behaviour is left unasserted so the fix is not blocked by a test that encodes the bug. Also,
`assign` returns 404 both for an unknown experiment and for a user outside the traffic share.

## Verification Strategy

- 64 tests pass; service coverage is 97% on the coverage-services.sh basis (was 49%).
- Mutations each failed tests, then were restored: flipped winner comparison (4 failures), min-sample 100 to 10,
  `ddof=1` to 0, traffic gate disabled (2), converters counted per event instead of per user (2), running-state
  update restriction removed (3).
- Not covered: `metrics.py` (Prometheus wiring) and the lifespan startup against Postgres.
