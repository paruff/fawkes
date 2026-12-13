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
    upstream["http://plausible"] = plausible(stats, {})


def plausible(stats: dict[str, int], breakdowns: dict[str, list[dict]]) -> Handler:
    """Plausible's Stats API v1: aggregate wraps each metric in {"value": ...}; breakdowns are flat result lists."""

    def answer(request: httpx.Request) -> httpx.Response:
        params = request.url.params
        assert params["site_id"], "Plausible needs site_id"
        if request.url.path == "/api/v1/stats/aggregate":
            return httpx.Response(200, json={"results": {k: {"value": v} for k, v in stats.items()}})
        assert request.url.path == "/api/v1/stats/breakdown", request.url
        return httpx.Response(200, json={"results": breakdowns.get(params["property"], [])})

    return answer


@given(parsers.parse('Plausible reports "{page}" as the top page with {views:d} views'))
def plausible_top_page(upstream: dict[str, Handler], page: str, views: int) -> None:
    previous = upstream["http://plausible"]
    pages = [{"page": page, "pageviews": views}, {"page": "/docs", "pageviews": views // 2}]
    with_pages = plausible({}, {"event:page": pages})

    def answer(request: httpx.Request) -> httpx.Response:
        page_breakdown = request.url.params.get("property") == "event:page"
        return with_pages(request) if page_breakdown else previous(request)

    upstream["http://plausible"] = answer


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

    def answer(request: httpx.Request) -> httpx.Response:
        if request.url.path.endswith("/stats"):  # no assignments yet
            return httpx.Response(404, json={"detail": "Experiment not found or insufficient data"})
        return httpx.Response(200, json=listing)

    upstream["http://experimentation"] = answer


@given(parsers.parse("Plausible reports {visitors:d} visitors and no feature goals"))
def no_feature_usage(upstream: dict[str, Handler], visitors: int) -> None:
    upstream["http://plausible"] = plausible({"visitors": visitors}, {"event:goal": []})


@given(
    parsers.parse(
        'Plausible reports {visitors:d} visitors, {users:d} of whom completed the "{goal}" goal {uses:d} times'
    )
)
def feature_goal(upstream: dict[str, Handler], visitors: int, users: int, goal: str, uses: int) -> None:
    goals = [{"goal": goal, "visitors": users, "events": uses}]
    upstream["http://plausible"] = plausible({"visitors": visitors}, {"event:goal": goals})


@given(
    parsers.parse(
        "its statistics show {a} converting {ca:d} of {na:d} and {b} {cb:d} of {nb:d}, with {winner} the significant winner"
    )
)
def experiment_stats(
    upstream: dict[str, Handler], a: str, ca: int, na: int, b: str, cb: int, nb: int, winner: str
) -> None:
    listing = upstream["http://experimentation"]
    variants = [
        {"variant": name, "sample_size": n, "conversions": c, "conversion_rate": c / n, "mean_value": c / n,
         "std_dev": 0.1, "confidence_interval": [c / n - 0.04, c / n + 0.04]}
        for name, c, n in ((a, ca, na), (b, cb, nb))
    ]  # fmt: skip
    stats = {
        "experiment_id": "exp-1", "experiment_name": "x", "status": "running", "variants": variants,
        "control_variant": a, "winner": winner, "statistical_significance": True, "p_value": 0.003,
        "confidence_level": 0.95, "effect_size": 0.4, "recommendation": f"Deploy {winner}", "sample_size_per_variant": na,
    }  # fmt: skip

    def answer(request: httpx.Request) -> httpx.Response:
        return httpx.Response(200, json=stats) if request.url.path.endswith("/stats") else listing(request)

    upstream["http://experimentation"] = answer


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


@then(parsers.parse('"{feature}" is adopted by {rate:d} percent of users with {uses:d} uses'))
def adopted(response: httpx.Response, feature: str, rate: int, uses: int) -> None:
    body = response.json()
    [usage] = body["features"]
    assert (usage["feature_name"], usage["adoption_rate"], usage["total_uses"]) == (feature, rate, uses)
    assert body["most_adopted"] == body["least_adopted"] == feature


@then(parsers.parse("{variant} converts at {rate:g} and is the significant winner"))
def winner(response: httpx.Response, variant: str, rate: float) -> None:
    (experiment,) = response.json()
    rates = {v["name"]: v["conversion_rate"] for v in experiment["variants"]}
    assert (rates[variant], experiment["winner"], experiment["is_significant"]) == (rate, variant, True)
