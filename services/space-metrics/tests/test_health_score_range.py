"""The health score is documented as 0-100; seven flow days a week must not push it higher."""

import pytest
from app.metrics import calculate_devex_health_score
from app.schemas import (
    ActivityMetrics,
    CommunicationMetrics,
    EfficiencyMetrics,
    PerformanceMetrics,
    SatisfactionMetrics,
)


@pytest.mark.parametrize(("days", "score"), [(0, 0.0), (3, 60.0), (5, 100.0), (6, 100.0), (7, 100.0)])
def test_flow_days_score_is_capped_at_100(days: float, score: float) -> None:
    result = calculate_devex_health_score(
        SatisfactionMetrics(response_count=0),
        PerformanceMetrics(),
        ActivityMetrics(
            commits_count=0,
            pull_requests_count=0,
            code_reviews_count=0,
            active_developers_count=0,
            platform_usage_count=0,
        ),
        CommunicationMetrics(cross_team_prs=0, mattermost_messages=0),
        EfficiencyMetrics(flow_state_days=days, friction_incidents=0),
    )
    assert result == score
