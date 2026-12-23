# Plan: run the DORA recording rules every 3 minutes

Found on 2026-12-23 from the alert channel. `NodeDiskIOSaturation` fired on the old system node (10.0.4.4,
nvme0n5) from 2026-12-19 and, after the node pool swap on 2026-12-22, on aks-sysv6-39684894-vmss000000
(10.0.4.200, nvme0n3) from 21:35Z, still firing at 09:50Z on 2026-12-23 with a disk queue of 26.7 (alert limit 10).
`PrometheusMissingRuleEvaluations` fired at 22:51Z for the dora-metrics group. The owner's `lsblk` on the node
shows nvme0n3 is the Prometheus data volume (20Gi PVC, mounted by the prometheus container).

Why: the dora-metrics group runs every 30s, and six of its rules read 30 days of samples (two read 35, via
`[5d] offset 30d`), including every bucket of the Tekton run-duration histogram. With 35 days kept and a 2Gi
memory limit, those reads come off the disk, so the disk stays busy and the group misses passes.

Change: the group's `interval` goes from 30s to 3m in the live values and in `rules/dora.yml`. That is 6 times
fewer 30-day reads. 3m stays under Prometheus's 5m lookback, so the recorded series never look stale between
passes, and `dora:change_incident:by_app`'s 60s to 600s window is still seen two or three times, so
`resets(...[30d])` counts each incident once. The DORA numbers are 30-day figures, so a 3-minute refresh changes
nothing a reader would notice.

Not changed: the disk class or size, and the rule expressions. If the alert keeps firing after this, the next step
is hourly pre-aggregation (record an hourly increase, then sum it over 30 days) or a faster disk.

## Verification Strategy

- `tests/unit/test_dora_rules_and_dashboards.py::test_the_30_day_rules_run_rarely_enough_to_spare_the_disk`
  (reference and live): red on main, green here.
- `promtool test rules tests/prometheus/dora_rules_test.yml` (Prometheus 3.5.4): SUCCESS; `promtool check rules`
  on `rules/dora.yml`: 22 rules.
- After Argo CD syncs: in Prometheus, `prometheus_rule_group_interval_seconds{rule_group=~".*dora-metrics"}` is
  180, `prometheus_rule_group_iterations_missed_total` for that group stops rising, and `NodeDiskIOSaturation`
  for nvme0n3 resolves in the alert channel.
