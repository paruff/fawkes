"""Unit tests for alert routing: who is told, through which channel, for which severity.

The HTTP client is a recording fake, so nothing leaves the process.
"""

from typing import Any

import pytest
from app.routing import AlertRouter

PAGERDUTY = "https://events.pagerduty.com/v2/enqueue"
SLACK = "https://slack.test/hook"
MATTERMOST = "https://mattermost.test/hook"
BACKSTAGE = "https://backstage.test"


class FakeResponse:
    def __init__(self, status_code: int, body: dict | None = None) -> None:
        self.status_code = status_code
        self._body = body or {}

    def json(self) -> dict:
        return self._body


class FakeHttp:
    """Records posts; answers Backstage owner lookups and webhook posts from the given tables."""

    def __init__(
        self,
        post_status: dict[str, int] | None = None,
        owners: dict[str, Any] | None = None,
        raise_on: set[str] | None = None,
    ) -> None:
        self.post_status = {PAGERDUTY: 202, SLACK: 200, MATTERMOST: 200, **(post_status or {})}
        self.owners = owners or {}
        self.raise_on = raise_on or set()
        self.posts: list[tuple[str, dict]] = []

    async def post(self, url: str, json: dict, timeout: float) -> FakeResponse:
        self.posts.append((url, json))
        if url in self.raise_on:
            raise RuntimeError("connection reset")
        return FakeResponse(self.post_status[url])

    async def get(self, url: str, timeout: float) -> FakeResponse:
        service = url.rsplit("/", 1)[1]
        outcome = self.owners.get(service)
        if isinstance(outcome, Exception):
            raise outcome
        if outcome is None:
            return FakeResponse(404)
        return FakeResponse(200, {"spec": {"owner": outcome}})


def group(score: float = 5.0, count: int = 1, services: tuple[str, ...] = ("api",), **annotations: str) -> dict:
    return {
        "id": "g1",
        "count": count,
        "priority_score": score,
        "first_seen": "2026-12-05T08:00:00Z",
        "alerts": [
            {"labels": {"alertname": "HighCPU", "service": s}, "annotations": {"summary": "CPU high", **annotations}}
            for s in services
        ],
    }


def router(http: FakeHttp, *, pagerduty: bool = True, slack: bool = True, mattermost: bool = True) -> AlertRouter:
    return AlertRouter(
        http,  # type: ignore[arg-type]
        BACKSTAGE,
        mattermost_webhook=MATTERMOST if mattermost else "",
        slack_webhook=SLACK if slack else "",
        pagerduty_api_key="pd-key" if pagerduty else "",
    )


@pytest.mark.parametrize(
    ("score", "severity"),
    [(10, "P0"), (8.0, "P0"), (7.99, "P1"), (6.0, "P1"), (5.99, "P2"), (4.0, "P2"), (3.99, "P3"), (0, "P3")],
)
def test_severity_thresholds(score: float, severity: str) -> None:
    """Each band starts exactly at its threshold."""
    assert router(FakeHttp())._calculate_severity(score) == severity


@pytest.mark.parametrize(
    ("score", "channels"),
    [
        (9.0, ["pagerduty", "slack", "mattermost"]),
        (7.0, ["slack", "mattermost"]),
        (5.0, ["mattermost"]),
        (1.0, ["mattermost"]),
    ],
)
async def test_severity_decides_who_is_told(score: float, channels: list[str]) -> None:
    """Only a critical alert pages; high goes to chat; medium and low only to Mattermost."""
    assert await router(FakeHttp()).route_alert_group(group(score)) == channels


async def test_unconfigured_channels_are_skipped() -> None:
    http = FakeHttp()
    assert await router(http, pagerduty=False, slack=False).route_alert_group(group(9.0)) == ["mattermost"]
    assert [url for url, _ in http.posts] == [MATTERMOST]
    assert await router(FakeHttp(), pagerduty=False, slack=False, mattermost=False).route_alert_group(group(9.0)) == []


async def test_a_channel_that_rejects_the_alert_is_not_reported() -> None:
    http = FakeHttp(post_status={PAGERDUTY: 500})
    assert await router(http).route_alert_group(group(9.0)) == ["slack", "mattermost"]


async def test_one_channel_failing_does_not_stop_the_others() -> None:
    http = FakeHttp(raise_on={SLACK})
    assert await router(http).route_alert_group(group(9.0)) == ["pagerduty", "mattermost"]


async def test_owners_are_deduplicated_and_lookup_failures_skipped() -> None:
    http = FakeHttp(owners={"api": "team-a", "web": "team-a", "db": RuntimeError("timeout"), "queue": "team-b"})
    owners = await router(http)._get_service_owners(group(services=("api", "web", "db", "queue", "unknown")))
    assert sorted(owners) == ["team-a", "team-b"]


async def test_runbooks_from_annotations_reach_the_chat_message() -> None:
    http = FakeHttp()
    await router(http, pagerduty=False, mattermost=False).route_alert_group(group(7.0, runbook_url="https://rb/1"))
    fields = {f["title"]: f["value"] for f in http.posts[0][1]["attachments"][0]["fields"]}
    assert fields["Runbooks"] == "• https://rb/1"
    assert fields["Owners"] == "Unknown"


async def test_no_runbook_field_when_there_are_no_runbooks() -> None:
    http = FakeHttp()
    await router(http, pagerduty=False, mattermost=False).route_alert_group(group(7.0))
    assert "Runbooks" not in {f["title"] for f in http.posts[0][1]["attachments"][0]["fields"]}


async def test_pagerduty_event_carries_key_owners_and_critical_severity() -> None:
    http = FakeHttp(owners={"api": "team-a"})
    await router(http, slack=False, mattermost=False).route_alert_group(group(9.0))
    url, event = http.posts[0]
    assert url == PAGERDUTY
    assert event["routing_key"] == "pd-key"
    assert event["payload"]["severity"] == "critical"
    assert event["payload"]["custom_details"]["owners"] == ["team-a"]


async def test_mattermost_message_lists_runbooks() -> None:
    http = FakeHttp()
    await router(http, pagerduty=False, slack=False).route_alert_group(group(5.0, runbook_url="https://rb/2"))
    assert "• https://rb/2" in http.posts[0][1]["text"]


async def test_senders_do_nothing_without_credentials() -> None:
    r = router(FakeHttp(), pagerduty=False, slack=False, mattermost=False)
    assert await r._send_to_pagerduty(group(), [], {}) is False
    assert await r._send_to_slack(group(), [], {}, "P1") is False
    assert await r._send_to_mattermost(group(), [], {}, "P1") is False


@pytest.mark.parametrize(
    ("alert_group", "expected"),
    [
        ({"alerts": []}, "Unknown alert"),
        (group(count=1), "HighCPU affecting api"),
        (group(count=3), "HighCPU affecting api (3 alerts)"),
    ],
)
def test_summary(alert_group: dict, expected: str) -> None:
    assert router(FakeHttp())._format_summary(alert_group) == expected


def test_details_show_three_alerts_then_a_count_and_fall_back_to_description() -> None:
    r = router(FakeHttp())
    many = group(count=5, services=("a", "b", "c", "d", "e"))
    assert r._format_details(many).splitlines() == ["CPU high"] * 3 + ["... and 2 more alerts"]
    described = {"count": 1, "alerts": [{"annotations": {"description": "disk almost full"}}]}
    assert r._format_details(described) == "disk almost full"
    assert r._format_details({"alerts": [{}]}) == "No details available"


def test_unknown_severity_gets_a_neutral_colour_and_emoji() -> None:
    r = router(FakeHttp())
    assert r._get_severity_color("P9") == "#808080"
    assert r._get_severity_emoji("P9") == "📝"
    assert r._get_severity_color("P0") == "danger"
