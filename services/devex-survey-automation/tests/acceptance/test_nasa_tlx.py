"""Steps for nasa_tlx.feature: the real service on PostgreSQL (see conftest.py), the real dashboard and alert rules."""

import json
import re
from pathlib import Path
from typing import Any

import httpx
from fastapi.testclient import TestClient
from prometheus_client import REGISTRY
from pytest_bdd import given, parsers, scenarios, then, when

scenarios("nasa_tlx.feature")

ROOT = Path(__file__).resolve().parents[4]
DASHBOARD = ROOT / "platform/apps/grafana/dashboards/nasa-tlx-cognitive-load.json"
DIMENSIONS = ["mental_demand", "physical_demand", "temporal_demand", "performance", "effort", "frustration"]


def submissions(task_type: str) -> float:
    return REGISTRY.get_sample_value("devex_nasa_tlx_submissions_total", {"task_type": task_type}) or 0.0


def submit(client: TestClient, user: str, task_type: str, **ratings: float) -> httpx.Response:
    body = {"task_type": task_type, **{d: 50.0 for d in DIMENSIONS}, **ratings}
    return client.post("/api/v1/nasa-tlx/submit", params={"user_id": user}, json=body)


@when("I open the assessment form", target_fixture="form")
def form(client: TestClient) -> str:
    response = client.get("/nasa-tlx")
    assert response.status_code == 200
    return response.text


@then("it has a 0 to 100 slider for each of:")
def sliders(form: str, datatable: list[list[str]]) -> None:
    for (label,) in datatable:
        words = label.lower().split()
        name = words[0] + "".join(w.title() for w in words[1:])  # the form's ids are camelCase
        assert label in form, label
        slider = re.search(rf'<input[^>]*id="{name}"[^>]*>', form)
        assert slider, f"no input for {name}"
        assert all(a in slider.group(0) for a in ('type="range"', 'min="0"', 'max="100"')), slider.group(0)


@then("it has optional duration and comment fields")
def optional_fields(form: str) -> None:
    for name in ("duration", "comment"):
        field = re.search(rf'<(input|textarea)[^>]*id="{name}"[^>]*>', form)
        assert field and "required" not in field.group(0), name


@when(
    parsers.parse(
        '"{user}" rates a "{task_type}" task {mental:g} mental, {physical:g} physical, {temporal:g} temporal, '
        "{performance:g} performance, {effort:g} effort, {frustration:g} frustration"
    ),
    target_fixture="result",
)
def rate_all(
    client: TestClient,
    user: str,
    task_type: str,
    mental: float,
    physical: float,
    temporal: float,
    performance: float,
    effort: float,
    frustration: float,
) -> dict[str, Any]:
    before = submissions(task_type)
    ratings = dict(zip(DIMENSIONS, (mental, physical, temporal, performance, effort, frustration), strict=True))
    response = submit(client, user, task_type, **ratings)
    assert response.status_code == 200, response.text
    return {"response": response.json(), "before": before, "task_type": task_type}


@then(parsers.parse("the assessment is stored with an overall workload of {workload:g}"))
def stored(client: TestClient, result: dict[str, Any], workload: float) -> None:
    assert result["response"]["overall_workload"] == workload
    [stored] = client.get("/api/v1/nasa-tlx/assessments").json()
    assert (stored["id"], stored["overall_workload"]) == (result["response"]["assessment_id"], workload)


@then(parsers.parse('the submission is counted for "{task_type}"'))
def counted(result: dict[str, Any], task_type: str) -> None:
    assert submissions(task_type) == result["before"] + 1


@when(
    parsers.parse('"{user}" submits a "{task_type}" assessment with {dimension} at {value:g}'), target_fixture="reply"
)
def submit_one(client: TestClient, user: str, task_type: str, dimension: str, value: float) -> httpx.Response:
    return submit(client, user, task_type, **{dimension: value})


@then(parsers.re(r"the assessment is (?P<outcome>accepted|rejected)$"))
def outcome(reply: httpx.Response, outcome: str) -> None:
    assert reply.status_code == {"accepted": 200, "rejected": 422}[outcome], reply.text


@given(parsers.parse('"{user}" rates a "{task_type}" task with an overall workload of {workload:g}'))
def rate_workload(client: TestClient, user: str, task_type: str, workload: float) -> None:
    ratings = {d: workload for d in DIMENSIONS} | {"performance": 100 - workload}
    response = submit(client, user, task_type, **ratings)
    assert response.status_code == 200, response.text
    assert response.json()["overall_workload"] == workload


@when("I ask for workload by task type", target_fixture="by_type")
def by_task_type(client: TestClient) -> dict[str, dict[str, Any]]:
    response = client.get("/api/v1/nasa-tlx/task-types")
    assert response.status_code == 200, response.text
    return {row["task_type"]: row for row in response.json()}


@then(parsers.parse('"{task_type}" shows {count:d} {_} averaging {average:g}'))
def task_type_stats(by_type: dict[str, dict[str, Any]], task_type: str, count: int, average: float) -> None:
    row = by_type[task_type]
    assert (row["total_assessments"], row["avg_workload"]) == (count, average), row


@then("every metric on the NASA-TLX dashboard is exported by the service")
def dashboard(client: TestClient) -> None:
    panels = json.loads(DASHBOARD.read_text())["dashboard"]["panels"]
    charted = {n for p in panels for t in p.get("targets", []) for n in re.findall(r"\bdevex_[a-z_]+", t["expr"])}
    exported = {m.name for m in REGISTRY.collect()} | {f"{m.name}_total" for m in REGISTRY.collect()}
    assert charted, "the dashboard charts no NASA-TLX metrics"
    assert charted <= exported, f"charted but not exported: {sorted(charted - exported)}"


@then(parsers.parse('the exported overall workload for "{task_type}" is {workload:g}'))
def exported_average(task_type: str, workload: float) -> None:
    labels = {"task_type": task_type}
    assert REGISTRY.get_sample_value("devex_nasa_tlx_overall_workload", labels) == workload


@when("someone lists assessments without signing in", target_fixture="listing")
def anonymous_listing(client: TestClient) -> httpx.Response:
    return client.get("/api/v1/nasa-tlx/assessments")


@then("no developer is identified")
def anonymous(listing: httpx.Response) -> None:
    assert listing.status_code in (401, 403) or "dev-1" not in listing.text, listing.text


@then(parsers.parse("a Prometheus alert fires when a task type's overall workload is above {threshold:d}"))
def alert(threshold: int) -> None:
    rule = re.compile(rf"alert:.*\n(?:.*\n){{0,3}}?\s*expr:.*devex_nasa_tlx_overall_workload[^\n]*>\s*{threshold}\b")
    assert any(rule.search(p.read_text()) for p in (ROOT / "platform").rglob("*.y*ml")), "no such alert rule"
