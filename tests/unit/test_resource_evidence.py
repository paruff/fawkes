"""scripts/resource-evidence.py turns Prometheus usage into a request-vs-use table (#3508, step 1).

Each test runs the script against a fake Prometheus that answers the seven queries it asks.
"""

from __future__ import annotations

import json
import subprocess
import sys
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

import pytest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "scripts" / "resource-evidence.py"

MI = 1024 * 1024


PODS = ["weaviate-0", "web-5d8f7c9b6d-abcde", "web-5d8f7c9b6d-fghij"]
CONTAINERS = ["weaviate", "web", "web"]


def samples(*values: float, gone_pod: float | None = None) -> list[dict]:
    """One sample per pod above; gone_pod adds a Tekton pod that no longer exists (usage, but no request)."""
    rows = [("fawkes", p, c, v) for p, c, v in zip(PODS, CONTAINERS, values, strict=True)]
    if gone_pod is not None:
        rows.append(("tekton", "build-run-pod", "step-build", gone_pod))
    return [{"metric": {"namespace": n, "pod": p, "container": c}, "value": [0, str(v)]} for n, p, c, v in rows]


# query kind -> samples; two pods of one Deployment exercise the workload grouping.
DATA: dict[str, list[dict]] = {
    "cpu_p95": samples(0.002, 0.100, 0.120, gone_pod=0.9),
    "cpu_max": samples(0.050, 0.300, 0.250, gone_pod=1.5),
    "mem_p95": samples(200 * MI, 100 * MI, 110 * MI),
    "mem_max": samples(250 * MI, 120 * MI, 130 * MI),
    "cpu_req": samples(0.5, 0.150, 0.150)
    + [{"metric": {"namespace": "fawkes", "pod": "new-0", "container": "new"}, "value": [0, "0.1"]}],
    "mem_req": samples(512 * MI, 128 * MI, 128 * MI),
    "throttle": samples(0.0, 0.25, 0.0),
}


def kind_of(query: str) -> str:
    """Name which of the script's seven queries this is, from the metric it reads."""
    if "cfs_throttled" in query:
        return "throttle"
    if "resource_requests" in query:
        return "mem_req" if 'resource="memory"' in query else "cpu_req"
    prefix = "cpu" if "container_cpu_usage" in query else "mem"
    return f"{prefix}_{'p95' if 'quantile_over_time' in query else 'max'}"


class FakeProm(BaseHTTPRequestHandler):
    seen: list[str] = []
    fail_throttle = False  # answer throttle queries with 422, as Prometheus does when one runs out of time
    fail_next = 0  # answer this many requests with 503, as an overloaded Prometheus does

    def do_GET(self) -> None:
        query = parse_qs(urlparse(self.path).query)["query"][0]
        FakeProm.seen.append(query)
        if FakeProm.fail_throttle and kind_of(query) == "throttle":
            self.send_response(422)
            self.end_headers()
            return
        if FakeProm.fail_next:
            FakeProm.fail_next -= 1
            self.send_response(503)
            self.end_headers()
            return
        body = json.dumps({"status": "success", "data": {"resultType": "vector", "result": DATA[kind_of(query)]}})
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(body.encode())

    def log_message(self, *args: object) -> None:
        return


@pytest.fixture()
def prom_url():
    FakeProm.seen = []
    FakeProm.fail_next = 0
    FakeProm.fail_throttle = False
    server = ThreadingHTTPServer(("127.0.0.1", 0), FakeProm)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    yield f"http://127.0.0.1:{server.server_port}"
    server.shutdown()


def run(url: str, *extra: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(SCRIPT), "--url", url, *extra], capture_output=True, text=True, timeout=60, check=False
    )


def row(output: str, workload: str) -> list[str]:
    for line in output.splitlines():
        cells = [c.strip() for c in line.strip("|").split("|")]
        if line.startswith("|") and cells[1] == workload:
            return cells
    raise AssertionError(f"no row for {workload} in:\n{output}")


def test_pods_of_one_deployment_become_one_row_with_the_worst_pod(prom_url: str) -> None:
    result = run(prom_url)
    assert result.returncode == 0, result.stderr
    cells = row(result.stdout, "web")
    assert cells[0] == "fawkes"
    assert cells[2] == "web"  # container
    assert cells[3] == "150m"  # CPU request
    assert cells[4] == "120m"  # p95: the larger pod
    assert cells[5] == "300m"  # max: the larger pod


def test_suggested_cpu_is_1_3_times_p95_but_never_below_the_observed_max(prom_url: str) -> None:
    result = run(prom_url)
    assert row(result.stdout, "weaviate")[6] == "50m"  # 1.3 x 2m = 10m, but it peaked at 50m
    assert row(result.stdout, "web")[6] == "300m"  # 1.3 x 120m = 160m, but it peaked at 300m: raise, don't cut


def test_suggested_memory_is_1_2_times_p95_working_set(prom_url: str) -> None:
    result = run(prom_url)
    cells = row(result.stdout, "weaviate")
    assert cells[7] == "512Mi"  # request
    assert cells[8] == "200Mi"  # p95
    assert cells[9] == "250Mi"  # max
    assert cells[10] == "256Mi"  # 1.2 x 200Mi = 240Mi, but it peaked at 250Mi, rounded up to 8Mi


def test_rows_are_sorted_by_cpu_gap_and_throttling_is_reported(prom_url: str) -> None:
    result = run(prom_url)
    names = [line.split("|")[2].strip() for line in result.stdout.splitlines() if line.startswith("| fawkes")]
    assert names == ["weaviate", "new", "web"]
    assert row(result.stdout, "web")[11] == "25%"
    assert row(result.stdout, "weaviate")[11] == "0%"


def test_totals_line_sums_requests_and_p95(prom_url: str) -> None:
    result = run(prom_url)
    assert "Total CPU requested: 900m" in result.stdout  # 500m + 2 x 150m + 100m: every pod counts
    assert "p95 sum: 242m" in result.stdout
    assert "suggested sum: 660m" in result.stdout  # 50m + 10m + 2 x 300m


def test_containers_without_a_current_request_are_counted_not_tabled(prom_url: str) -> None:
    result = run(prom_url)
    assert "step-build" not in result.stdout
    assert "1 containers had usage but no current CPU request" in result.stdout


def test_unreachable_prometheus_exits_nonzero_and_says_why() -> None:
    result = run("http://127.0.0.1:9")
    assert result.returncode == 1
    assert "127.0.0.1:9" in result.stderr


def test_a_busy_prometheus_answering_503_once_is_retried(prom_url: str) -> None:
    FakeProm.fail_next = 1
    result = run(prom_url, "--retry-wait", "0")
    assert result.returncode == 0, result.stderr
    assert "| fawkes | web |" in result.stdout


def test_throttle_queries_that_time_out_are_logged_and_shown_as_unknown_not_zero(prom_url: str) -> None:
    FakeProm.fail_throttle = True
    result = run(prom_url, "--retry-wait", "0")
    assert result.returncode == 0, result.stderr
    assert "throttle" in result.stderr
    assert row(result.stdout, "web")[11] == "n/a"
    assert row(result.stdout, "web")[3] == "150m"  # everything else is still read


def test_a_container_with_a_request_but_no_usage_yet_is_a_row_not_a_crash(prom_url: str) -> None:
    result = run(prom_url)
    assert result.returncode == 0, result.stderr
    assert row(result.stdout, "new")[4] == "0m"  # p95
