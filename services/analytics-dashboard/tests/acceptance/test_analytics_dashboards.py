"""Steps for analytics_dashboards.feature: the real service, with Plausible and experimentation faked at their APIs."""

from collections.abc import Callable, Iterator

import httpx
import pytest
from app import data_aggregator
from app.main import app
from fastapi.testclient import TestClient
from prometheus_client import REGISTRY
from pytest_bdd import given, parsers, scenarios, then, when

scenarios("analytics_dashboards.feature")

Handler = Callable[[httpx.Request], httpx.Response]


# The app registers global Prometheus metrics at startup, so one client serves the whole module; each scenario gets a
# fresh set of faked upstreams (anything unmapped is unreachable).
UPSTREAM: dict[str, Handler] = {}


@pytest.fixture
def upstream() -> Iterator[dict[str, Handler]]:
    UPSTREAM.clear()
    yield UPSTREAM
    UPSTREAM.clear()


@pytest.fixture(scope="module")
def client() -> Iterator[TestClient]:
    def route(request: httpx.Request) -> httpx.Response:
        for prefix, handler in UPSTREAM.items():
            if str(request.url).startswith(prefix):
                return handler(request)
        raise httpx.ConnectError("unreachable", request=request)

    real = httpx.AsyncClient
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(
            data_aggregator.httpx, "AsyncClient", lambda **kw: real(transport=httpx.MockTransport(route), **kw)
        )
        with TestClient(app) as test_client:
            app.state.data_aggregator._cache.clear()
            yield test_client


@pytest.fixture(autouse=True)
def fresh_cache(client: TestClient) -> None:
    app.state.data_aggregator._cache.clear()  # usage trends are cached for 5 minutes


@given(
    parsers.parse(
        "Plausible reports {visitors:d} visitors, {views:d} page views, a {bounce:d} percent bounce rate "
        "and {duration:d} second visits"
    )
)
def plausible_totals(upstream: dict[str, Handler], visitors: int, views: int, bounce: int, duration: int) -> None:
    stats = {"visitors": visitors, "pageviews": views, "bounce_rate": bounce, "visit_duration": duration}
    upstream["http://plausible"] = lambda _: httpx.Response(200, json=stats)


@given(parsers.parse('Plausible reports "{page}" as the top page with {views:d} views'))
def plausible_top_page(upstream: dict[str, Handler], page: str, views: int) -> None:
    previous = upstream["http://plausible"]

    def with_pages(request: httpx.Request) -> httpx.Response:
        stats = previous(request).json()
        return httpx.Response(200, json={**stats, "top_pages": {page: views, "/docs": views // 2}, "sources": {}})

    upstream["http://plausible"] = with_pages


@given("Plausible is unreachable")
def plausible_down(upstream: dict[str, Handler]) -> None:
    """Nothing is mapped for Plausible, so its calls fail to connect."""


@given(
    parsers.parse('the experimentation service lists a running experiment "{name}" with variants {first} and {second}')
)
def experiment_listed(upstream: dict[str, Handler], name: str, first: str, second: str) -> None:
    # The experimentation service's real ExperimentList shape (services/experimentation/app/models.py).
    experiment = {
        "id": "exp-1", "name": name, "description": "d", "hypothesis": "h", "status": "running",
        "variants": [{"name": v, "allocation": 0.5, "config": {}} for v in (first, second)],
        "metrics": ["conversion"], "target_sample_size": 1000, "significance_level": 0.05,
        "traffic_allocation": 1.0, "created_at": "2026-12-01T00:00:00Z", "started_at": "2026-12-01T00:00:00Z",
        "stopped_at": None,
    }  # fmt: skip
    listing = {"experiments": [experiment], "total": 1, "skip": 0, "limit": 100}
    upstream["http://experimentation"] = lambda _: httpx.Response(200, json=listing)


@given("no feature usage has been recorded")
def no_feature_usage(upstream: dict[str, Handler]) -> None:
    """No event source is mapped, so nothing has been recorded."""


@when("I check the dashboard service health", target_fixture="response")
def health(client: TestClient) -> httpx.Response:
    return client.get("/health")


@when("I open the usage trends", target_fixture="response")
def usage_trends(client: TestClient) -> httpx.Response:
    return client.get("/api/v1/usage-trends", params={"time_range": "7d"})


@when("I open the experiment results", target_fixture="response")
def experiment_results(client: TestClient) -> httpx.Response:
    return client.get("/api/v1/experiment-results")


@when("I open feature adoption", target_fixture="response")
def feature_adoption(client: TestClient) -> httpx.Response:
    return client.get("/api/v1/feature-adoption")


@then("it reports itself healthy")
def is_healthy(response: httpx.Response) -> None:
    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


@then(
    parsers.parse(
        "the dashboard shows {users:d} users, {views:d} page views, a {bounce:d} percent bounce rate "
        "and {duration:d} second sessions"
    )
)
def shows_usage(response: httpx.Response, users: int, views: int, bounce: int, duration: int) -> None:
    body = response.json()
    got = (body["total_users"], body["page_views"], body["bounce_rate"], body["avg_session_duration"])
    assert got == (users, views, bounce, duration)


@then(parsers.parse('"{page}" is the top page with {views:d} views'))
def top_page(response: httpx.Response, page: str, views: int) -> None:
    pages = response.json()["top_pages"]
    assert max(pages, key=pages.get) == page and pages[page] == views


@then("the usage numbers are exported for Prometheus")
def usage_exported(response: httpx.Response) -> None:
    body = response.json()
    assert REGISTRY.get_sample_value("analytics_total_users") == body["total_users"]
    assert REGISTRY.get_sample_value("analytics_bounce_rate_percentage") == body["bounce_rate"]


@then("the dashboard says usage data is unavailable")
def usage_unavailable(response: httpx.Response) -> None:
    assert response.status_code == 503


@then(parsers.parse('the dashboard shows "{name}" as running with variants {first} and {second}'))
def shows_experiment(response: httpx.Response, name: str, first: str, second: str) -> None:
    assert response.status_code == 200
    (experiment,) = response.json()
    assert (experiment["experiment_name"], experiment["status"]) == (name, "running")
    assert [v["name"] for v in experiment["variants"]] == [first, second]


@then("the dashboard shows no adopted features")
def no_features(response: httpx.Response) -> None:
    assert response.json()["total_features"] == 0
