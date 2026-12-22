#!/usr/bin/env python3
"""Print a request-vs-use table for every container, from Prometheus (#3508, step 1).

Over the last --days (default 7): p95 and max CPU and working-set memory, current requests, and the worst day's
share of CPU periods throttled. Pods of one controller become one row carrying the worst pod's figures.
Suggested requests: CPU 1.3 x p95, memory 1.2 x p95, never below the observed max, rounded up to 10m and 8Mi.
They are a starting point for a human to approve, not a value to apply.

Use `kubectl port-forward -n monitoring svc/prometheus-prometheus 9090` and --url http://localhost:9090.
Read-only (instant queries). Exits 1 when Prometheus can't be reached.
"""

from __future__ import annotations

import argparse
import http.client
import json
import math
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

CPU_FACTOR = 1.3
MEM_FACTOR = 1.2
MI = 1024 * 1024
USAGE = '{container!="",container!="POD"}'

# Deployment pods end in -<hash>-<5 chars>, StatefulSet pods in -<ordinal>, DaemonSet pods in -<5 chars from
# Kubernetes' generateName alphabet, which has no vowels>.
_SUFFIXES = (
    re.compile(r"-[a-z0-9]{8,10}-[a-z0-9]{5}$"),
    re.compile(r"-\d+$"),
    re.compile(r"-[bcdfghjklmnpqrstvwxz2456789]{5}$"),
)


def workload_of(pod: str) -> str:
    """The controller's name for a pod name."""
    for suffix in _SUFFIXES:
        stripped = suffix.sub("", pod)
        if stripped != pod:
            return stripped
    return pod


def queries(days: int) -> dict[str, str]:
    cpu = f"rate(container_cpu_usage_seconds_total{USAGE}[5m])"
    mem = f"container_memory_working_set_bytes{USAGE}"
    sub = f"{days}d:5m"
    return {
        "cpu_p95": f"quantile_over_time(0.95, {cpu}[{sub}])",
        "cpu_max": f"max_over_time({cpu}[{sub}])",
        "mem_p95": f"quantile_over_time(0.95, {mem}[{days}d])",
        "mem_max": f"max_over_time({mem}[{days}d])",
        "cpu_req": 'kube_pod_container_resource_requests{resource="cpu",container!=""}',
        "mem_req": 'kube_pod_container_resource_requests{resource="memory",container!=""}',
        # A 1d window per day (see collect): one query over the whole window times out on a busy Prometheus.
        "throttle": (
            f"increase(container_cpu_cfs_throttled_periods_total{USAGE}[1d])"
            f" / increase(container_cpu_cfs_periods_total{USAGE}[1d])"
        ),
    }


RETRIES = 3
RETRY_WAIT = 15.0


def query(url: str, expr: str, offset_days: int = 0, retry_wait: float = RETRY_WAIT) -> list[dict]:
    if offset_days:
        expr = expr.replace("[1d]", f"[1d] offset {offset_days}d")
    full = f"{url.rstrip('/')}/api/v1/query?{urllib.parse.urlencode({'query': expr})}"
    for attempt in range(1, RETRIES + 1):
        try:
            with urllib.request.urlopen(full, timeout=300) as resp:
                body = json.load(resp)
            break
        except (urllib.error.HTTPError, http.client.RemoteDisconnected) as exc:
            busy = isinstance(exc, http.client.RemoteDisconnected) or exc.code == 503
            if not busy or attempt == RETRIES:
                raise
            print(f"resource-evidence: Prometheus busy ({exc}), retry {attempt}/{RETRIES - 1}", file=sys.stderr)
            time.sleep(retry_wait)
    if body.get("status") != "success":
        raise RuntimeError(f"Prometheus rejected {expr!r}: {body}")
    return body["data"]["result"]


def collect(url: str, days: int, retry_wait: float = RETRY_WAIT) -> dict[tuple[str, str, str], dict[str, float]]:
    """(namespace, workload, container) -> {kind: worst value across that workload's pods}."""
    rows: dict[tuple[str, str, str], dict[str, float]] = {}
    throttle_unread = False
    for kind, expr in queries(days).items():
        # Throttling is read one day at a time, keeping the worst day, so a throttled build day isn't averaged away.
        days_back = range(days) if kind == "throttle" else range(1)
        results = []
        for day in days_back:
            try:
                results += query(url, expr, offset_days=day, retry_wait=retry_wait)
            except urllib.error.HTTPError as exc:
                if kind != "throttle":
                    raise
                # The heaviest query: report the gap rather than lose the rest of the table.
                print(f"resource-evidence: throttle read failed for day -{day} ({exc}); shown as n/a", file=sys.stderr)
                throttle_unread = True
        for item in results:
            labels = item["metric"]
            value = float(item["value"][1])
            if math.isnan(value):
                continue
            key = (labels["namespace"], workload_of(labels["pod"]), labels["container"])
            stats = rows.setdefault(key, {})
            stats[kind] = max(stats.get(kind, 0.0), value)
            stats[f"{kind}_sum"] = stats.get(f"{kind}_sum", 0.0) + value  # every pod, for the totals
            if kind == "cpu_req":
                stats["pods"] = stats.get("pods", 0.0) + 1
    if throttle_unread:  # a partial set of days can't give the worst day, so show none
        for stats in rows.values():
            stats.pop("throttle", None)
            stats["throttle_unread"] = 1.0
    return rows


def ceil_to(value: float, step: float) -> float:
    return math.ceil(value / step - 1e-9) * step


def suggest_cpu(p95: float, peak: float) -> float:
    """Cores: 1.3 x p95, never below the observed peak, up to the next 10m (at least 10m)."""
    return max(ceil_to(max(p95 * CPU_FACTOR, peak), 0.010), 0.010)


def suggest_mem(p95: float, peak: float) -> float:
    """Bytes: 1.2 x p95 working set, never below the observed peak, up to the next 8Mi."""
    return ceil_to(max(p95 * MEM_FACTOR, peak), 8 * MI)


def mcpu(cores: float) -> str:
    return f"{round(cores * 1000)}m"


def mi(size: float) -> str:
    return f"{round(size / MI)}Mi"


def render(rows: dict[tuple[str, str, str], dict[str, float]], days: int) -> str:
    table = []
    untracked = 0
    for (ns, name, container), s in rows.items():
        if not s.get("cpu_req"):
            untracked += 1  # finished pods, or pods that set no request: kube-state-metrics has no series for either
            continue
        cpu_req, p95, cpu_max = s["cpu_req"], s.get("cpu_p95", 0.0), s.get("cpu_max", 0.0)
        cpu_ask = suggest_cpu(p95, cpu_max)
        mem_p95, mem_max = s.get("mem_p95", 0.0), s.get("mem_max", 0.0)
        throttled = "n/a" if s.get("throttle_unread") else f"{round(s.get('throttle', 0.0) * 100)}%"
        cells = [ns, name, container, *map(mcpu, (cpu_req, p95, cpu_max, cpu_ask))]
        cells += [*map(mi, (s.get("mem_req", 0.0), mem_p95, mem_max, suggest_mem(mem_p95, mem_max))), throttled]
        table.append((cpu_req - cpu_ask, ns, name, cells))
    table.sort(key=lambda r: (-r[0], r[1], r[2]))

    head = [
        "Namespace", "Workload", "Container", "CPU req", "CPU p95", "CPU max", "CPU suggested",
        "Mem req", "Mem p95", "Mem max", "Mem suggested", "Throttled",
    ]  # fmt: skip
    lines = [
        f"Window: last {days} days. Rows are sorted by CPU request minus suggested request, largest first.",
        "",
        "| " + " | ".join(head) + " |",
        "|" + "|".join(["---"] * len(head)) + "|",
    ]
    lines += ["| " + " | ".join(r[3]) + " |" for r in table]
    tracked = [s for s in rows.values() if s.get("cpu_req")]
    req = sum(s["cpu_req_sum"] for s in tracked)
    p95s = sum(s.get("cpu_p95", 0.0) * s["pods"] for s in tracked)  # worst pod x pods: an upper bound
    sug = sum(suggest_cpu(s.get("cpu_p95", 0.0), s.get("cpu_max", 0.0)) * s["pods"] for s in tracked)
    lines += [
        "",
        f"Total CPU requested: {mcpu(req)}; p95 sum: {mcpu(p95s)}; suggested sum: {mcpu(sug)}.",
        f"{untracked} containers had usage but no current CPU request (finished pods, or none set): not tabled.",
    ]
    return "\n".join(lines) + "\n"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--url", required=True, help="Prometheus base URL, e.g. http://localhost:9090")
    parser.add_argument("--days", type=int, default=7, help="window to measure over (default 7)")
    parser.add_argument("--retry-wait", type=float, default=RETRY_WAIT, help="seconds to wait after a 503")
    args = parser.parse_args()
    try:
        rows = collect(args.url, args.days, args.retry_wait)
    except (urllib.error.URLError, OSError, RuntimeError) as exc:
        print(f"resource-evidence: cannot read Prometheus at {args.url}: {exc}", file=sys.stderr)
        return 1
    sys.stdout.write(render(rows, args.days))
    return 0


if __name__ == "__main__":
    sys.exit(main())
