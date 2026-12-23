#!/usr/bin/env python3
"""Send one deploy event the way a pipeline Fawkes doesn't run would, and check it reaches Prometheus (#3179).

The event is a CDEvents service.deployed, sent as an OTLP/HTTP metric data point: a monotonic sum with a delta of 1
and the event's fields as attributes. The collector's deltatocumulative processor turns it into the counter
cdevents_service_deployed_total. The sender never sets host.name: each collector pod labels its own counter with it.

A check run must not look like a real deploy, so production is refused as the environment.

Usage: send-deploy-event.py --service S --environment E --endpoint URL [--prometheus URL] [--print]
"""

import argparse
import json
import sys
import time
import urllib.parse
import urllib.request

METRIC = "cdevents.service.deployed"
COUNTER = "cdevents_service_deployed_total"
DELTA = 1


def _attrs(values: dict[str, str]) -> list[dict]:
    return [{"key": k, "value": {"stringValue": v}} for k, v in values.items()]


def body(service: str, environment: str, outcome: str, now_ns: int) -> dict:
    point = {
        "startTimeUnixNano": str(now_ns - 1_000_000_000),
        "timeUnixNano": str(now_ns),
        "asInt": "1",
        "attributes": _attrs({"service": service, "environment": environment, "outcome": outcome}),
    }
    metric = {"name": METRIC, "sum": {"aggregationTemporality": DELTA, "isMonotonic": True, "dataPoints": [point]}}
    return {
        "resourceMetrics": [
            {
                "resource": {"attributes": _attrs({"service.name": "cdevents-sender"})},
                "scopeMetrics": [{"scope": {"name": "fawkes.send-deploy-event"}, "metrics": [metric]}],
            }
        ]
    }


def send(endpoint: str, payload: dict) -> None:
    request = urllib.request.Request(
        endpoint.rstrip("/") + "/v1/metrics",
        data=json.dumps(payload).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=10) as response:
        response.read()


def found(prometheus: str, query: str) -> bool:
    url = prometheus.rstrip("/") + "/api/v1/query?" + urllib.parse.urlencode({"query": query})
    with urllib.request.urlopen(url, timeout=10) as response:
        return bool(json.load(response)["data"]["result"])


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--service", required=True)
    parser.add_argument("--environment", required=True)
    parser.add_argument("--outcome", default="success")
    parser.add_argument("--endpoint", required=True, help="the collector's OTLP/HTTP base URL")
    parser.add_argument("--prometheus", help="Prometheus base URL; if set, wait for the counter there")
    parser.add_argument("--timeout", type=float, default=120)
    parser.add_argument("--interval", type=float, default=10)
    parser.add_argument("--print", action="store_true", help="print the OTLP body and send nothing")
    args = parser.parse_args(argv)
    if args.environment in {"production", "prod"}:
        parser.error("a check must not count as a production deploy")

    payload = body(args.service, args.environment, args.outcome, time.time_ns())
    if args.print:
        print(json.dumps(payload, indent=2))
        return 0
    send(args.endpoint, payload)
    print(f"sent {METRIC} for {args.service} in {args.environment}")
    if not args.prometheus:
        return 0

    query = f'{COUNTER}{{service="{args.service}",environment="{args.environment}"}}'
    deadline = time.monotonic() + args.timeout
    while True:
        if found(args.prometheus, query):
            print(f"{COUNTER} for {args.service} reached Prometheus")
            return 0
        if time.monotonic() >= deadline:
            print(f"{query} not in Prometheus after {args.timeout:g}s", file=sys.stderr)
            return 1
        time.sleep(args.interval)


if __name__ == "__main__":
    sys.exit(main())
