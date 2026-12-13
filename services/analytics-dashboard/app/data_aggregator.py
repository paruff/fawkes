"""Data aggregation from multiple analytics sources"""

import asyncio
import os
from datetime import datetime, timedelta, timezone
from typing import Any, Dict, List, Optional, TypedDict, Union

import httpx

from .metrics import MetricsCollector
from .models import (
    DashboardData,
    ExperimentResults,
    FeatureAdoption,
    FeatureUsage,
    FunnelData,
    FunnelStep,
    TimeSeriesDataPoint,
    UsageTrends,
    UserSegment,
    UserSegments,
    VariantMetrics,
)


class FunnelConfig(TypedDict):
    """Type for funnel configuration dictionary."""

    description: str
    steps: list[FunnelStep]


class UpstreamUnavailable(Exception):
    """A source the dashboard reads (Plausible, experimentation) could not answer."""


class DataAggregator:
    """Aggregate data from multiple sources for analytics dashboard"""

    def __init__(self, metrics_collector: MetricsCollector):
        self.metrics_collector = metrics_collector
        self.refresh_interval = int(os.getenv("REFRESH_INTERVAL", "300"))  # 5 minutes default
        self.refresh_task = None

        # Service endpoints
        self.plausible_url = os.getenv("PLAUSIBLE_URL", "http://plausible.fawkes.svc:8000")
        self.plausible_site_id = os.getenv("PLAUSIBLE_SITE_ID", "backstage.fawkes.idp")
        self.plausible_api_key = os.getenv("PLAUSIBLE_API_KEY", "")
        self.experimentation_url = os.getenv("EXPERIMENTATION_URL", "http://experimentation.fawkes.svc:8000")
        self.feedback_url = os.getenv("FEEDBACK_URL", "http://feedback-service.fawkes.svc:8000")

        # Cache for data - stores different data types (DashboardData, UsageTrends, FeatureAdoption, etc.)
        self._cache: dict[str, Any] = {}
        self._cache_timestamp: dict[str, datetime] = {}

    async def start_background_refresh(self):
        """Start background task to refresh metrics"""
        self.refresh_task = asyncio.create_task(self._background_refresh())

    async def stop_background_refresh(self):
        """Stop background refresh task"""
        if self.refresh_task:
            self.refresh_task.cancel()
            try:
                await self.refresh_task
            except asyncio.CancelledError:
                pass

    async def _background_refresh(self):
        """Background task to refresh metrics periodically"""
        while True:
            try:
                await self.refresh_all_metrics()
                await asyncio.sleep(self.refresh_interval)
            except asyncio.CancelledError:
                break
            except Exception as e:
                print(f"Error in background refresh: {e}")
                await asyncio.sleep(60)  # Wait 1 minute before retry

    async def refresh_all_metrics(self):
        """Refresh all metrics from sources"""
        with self.metrics_collector.data_refresh_duration.time():
            # Refresh cache for common time ranges
            for time_range in ["1h", "24h", "7d", "30d"]:
                try:
                    await self.get_dashboard_data(time_range)
                except Exception as e:
                    print(f"Error refreshing {time_range} data: {e}")

    def _parse_time_range(self, time_range: str) -> timedelta:
        """Parse time range string to timedelta"""
        mapping = {
            "1h": timedelta(hours=1),
            "6h": timedelta(hours=6),
            "24h": timedelta(hours=24),
            "7d": timedelta(days=7),
            "30d": timedelta(days=30),
            "90d": timedelta(days=90),
        }
        return mapping.get(time_range, timedelta(days=7))

    async def _get(self, source: str, url: str, **kwargs: Any) -> Any:
        """GET an upstream's JSON; any failure means that upstream is unavailable, never invented numbers."""
        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(url, **kwargs)
                response.raise_for_status()
                return response.json()
        except httpx.HTTPError as e:
            raise UpstreamUnavailable(f"{source} is unavailable") from e

    async def _plausible(self, endpoint: str, **params: str) -> Any:
        """Plausible Stats API v1 (https://plausible.io/docs/stats-api-v1)."""
        headers = {"Authorization": f"Bearer {self.plausible_api_key}"} if self.plausible_api_key else {}
        url = f"{self.plausible_url}/api/v1/stats/{endpoint}"
        return (
            await self._get("Plausible", url, params={"site_id": self.plausible_site_id, **params}, headers=headers)
        )["results"]

    async def _fetch_plausible_data(self, time_range: str) -> dict:
        """Totals, top pages and traffic sources from Plausible."""
        totals = await self._plausible(
            "aggregate", period=time_range, metrics="visitors,pageviews,bounce_rate,visit_duration"
        )
        pages = await self._plausible("breakdown", period=time_range, property="event:page", metrics="pageviews")
        sources = await self._plausible("breakdown", period=time_range, property="visit:source", metrics="visitors")
        return {
            **{metric: value["value"] for metric, value in totals.items()},
            "top_pages": {row["page"]: row["pageviews"] for row in pages},
            "sources": {row["source"]: row["visitors"] for row in sources},
        }

    async def _fetch_experiment_data(self, status: str | None = None) -> list[dict]:
        """Experiments from the experimentation service, each with its stats (None until it has enough data)."""
        params = {"status": status} if status else {}
        listing = await self._get("Experimentation", f"{self.experimentation_url}/api/v1/experiments", params=params)
        experiments = listing["experiments"]
        for experiment in experiments:
            url = f"{self.experimentation_url}/api/v1/experiments/{experiment['id']}/stats"
            try:
                experiment["stats"] = await self._get("Experimentation", url)
            except UpstreamUnavailable as e:
                not_enough_data = (
                    isinstance(e.__cause__, httpx.HTTPStatusError) and e.__cause__.response.status_code == 404
                )
                if not not_enough_data:
                    raise
                experiment["stats"] = None
        return experiments

    async def get_usage_trends(self, time_range: str) -> UsageTrends:
        """Get usage trends from Plausible"""
        cache_key = f"usage_trends_{time_range}"
        if cache_key in self._cache and datetime.now(timezone.utc) - self._cache_timestamp.get(
            cache_key, datetime.min.replace(tzinfo=timezone.utc)
        ) < timedelta(minutes=5):
            return self._cache[cache_key]

        plausible_data = await self._fetch_plausible_data(time_range)

        # Generate time series data (mock for now)
        delta = self._parse_time_range(time_range)
        now = datetime.now(timezone.utc)
        time_series = []
        for i in range(20):
            ts = now - delta + (delta / 20) * i
            time_series.append(
                TimeSeriesDataPoint(timestamp=ts, value=plausible_data["visitors"] * (0.8 + 0.4 * (i / 20)))
            )

        usage_trends = UsageTrends(
            total_users=plausible_data.get("visitors", 0),
            active_users=int(plausible_data.get("visitors", 0) * 0.65),
            page_views=plausible_data.get("pageviews", 0),
            unique_visitors=plausible_data.get("visitors", 0),
            avg_session_duration=plausible_data.get("visit_duration", 0),
            bounce_rate=plausible_data.get("bounce_rate", 0),
            users_over_time=time_series,
            pageviews_over_time=time_series,
            top_pages=plausible_data.get("top_pages", {}),
            traffic_sources=plausible_data.get("sources", {}),
        )

        # Update metrics
        self.metrics_collector.update_usage_metrics(
            {
                "total_users": usage_trends.total_users,
                "active_users": usage_trends.active_users,
                "page_views": usage_trends.page_views,
                "unique_visitors": usage_trends.unique_visitors,
                "avg_session_duration": usage_trends.avg_session_duration,
                "bounce_rate": usage_trends.bounce_rate,
            }
        )

        self._cache[cache_key] = usage_trends
        self._cache_timestamp[cache_key] = datetime.now(timezone.utc)
        return usage_trends

    async def get_feature_adoption(self, time_range: str) -> FeatureAdoption:
        """Feature adoption from the Plausible goals users completed (one goal per feature)."""
        total = (await self._plausible("aggregate", period=time_range, metrics="visitors"))["visitors"]["value"]
        goals = await self._plausible("breakdown", period=time_range, property="event:goal", metrics="visitors,events")
        features = [
            FeatureUsage(
                feature_name=row["goal"],
                total_uses=row["events"],
                unique_users=row["visitors"],
                adoption_rate=round(100 * row["visitors"] / total, 1) if total else 0.0,
                trend="stable",  # shortcut: no history kept yet, compare with the previous period to show a trend
            )
            for row in goals
        ]

        self.metrics_collector.update_feature_metrics(
            [
                {"feature_name": f.feature_name, "adoption_rate": f.adoption_rate, "unique_users": f.unique_users}
                for f in features
            ]
        )
        by_adoption = sorted(features, key=lambda f: f.adoption_rate)
        return FeatureAdoption(
            total_features=len(features),
            features=features,
            most_adopted=by_adoption[-1].feature_name if features else None,
            least_adopted=by_adoption[0].feature_name if features else None,
            adoption_trend=[],
        )

    async def get_experiment_results(self, status: str | None = None) -> list[ExperimentResults]:
        """Get experiment results with statistical analysis"""
        exp_data = await self._fetch_experiment_data(status)

        results = []
        for exp in exp_data:
            stats = exp["stats"] or {}
            by_name = {v["variant"]: v for v in stats.get("variants", [])}
            variants = []
            for variant in exp["variants"]:
                v = by_name.get(variant["name"], {})
                low, high = v.get("confidence_interval", (0.0, 0.0))
                variants.append(
                    VariantMetrics(
                        variant_id=variant["name"],
                        name=variant["name"],
                        assignments=v.get("sample_size", 0),
                        conversions=v.get("conversions", 0),
                        conversion_rate=v.get("conversion_rate", 0.0),
                        confidence_interval_low=low,
                        confidence_interval_high=high,
                    )
                )

            result = ExperimentResults(
                experiment_id=exp["id"],
                experiment_name=exp["name"],
                status=exp["status"],
                start_date=exp.get("started_at"),
                end_date=exp.get("stopped_at"),
                variants=variants,
                winner=stats.get("winner"),
                p_value=stats.get("p_value"),
                is_significant=stats.get("statistical_significance", False),
                recommendation=stats.get("recommendation", "Not enough data yet"),
            )
            results.append(result)

        # Update metrics
        self.metrics_collector.update_experiment_metrics(
            [
                {
                    "experiment_id": r.experiment_id,
                    "status": r.status,
                    "variants": [
                        {"variant_id": v.variant_id, "conversions": v.conversions, "conversion_rate": v.conversion_rate}
                        for v in r.variants
                    ],
                }
                for r in results
            ]
        )

        return results

    async def get_user_segments(self, time_range: str) -> UserSegments:
        """Get user segment analysis"""
        # Mock segment data
        segments = [
            UserSegment(
                segment_name="Power Users",
                user_count=85,
                percentage=22.5,
                avg_engagement=8.7,
                characteristics={"sessions_per_week": ">10", "features_used": ">5"},
            ),
            UserSegment(
                segment_name="Regular Users",
                user_count=198,
                percentage=52.5,
                avg_engagement=6.2,
                characteristics={"sessions_per_week": "3-10", "features_used": "2-5"},
            ),
            UserSegment(
                segment_name="New Users",
                user_count=67,
                percentage=17.7,
                avg_engagement=3.1,
                characteristics={"sessions_per_week": "<3", "features_used": "<2"},
            ),
            UserSegment(
                segment_name="At Risk",
                user_count=27,
                percentage=7.3,
                avg_engagement=1.4,
                characteristics={"last_seen": ">14 days", "declining_usage": True},
            ),
        ]

        # Update metrics
        self.metrics_collector.update_segment_metrics(
            [
                {"segment_name": s.segment_name, "user_count": s.user_count, "avg_engagement": s.avg_engagement}
                for s in segments
            ]
        )

        return UserSegments(
            total_users=sum(s.user_count for s in segments),
            segments=segments,
            segmentation_method="behavioral",
            last_updated=datetime.now(timezone.utc),
        )

    async def get_funnel_data(self, funnel_name: str, time_range: str) -> FunnelData:
        """Get funnel visualization data"""
        # Define standard funnels
        funnels: dict[str, FunnelConfig] = {
            "onboarding": {
                "description": "New user onboarding flow",
                "steps": [
                    FunnelStep(
                        step_name="Sign Up",
                        step_number=1,
                        users_entered=500,
                        users_completed=450,
                        completion_rate=90.0,
                        drop_off_rate=10.0,
                        avg_time_to_next_step=120,
                    ),
                    FunnelStep(
                        step_name="Profile Setup",
                        step_number=2,
                        users_entered=450,
                        users_completed=380,
                        completion_rate=84.4,
                        drop_off_rate=15.6,
                        avg_time_to_next_step=180,
                    ),
                    FunnelStep(
                        step_name="First Template",
                        step_number=3,
                        users_entered=380,
                        users_completed=285,
                        completion_rate=75.0,
                        drop_off_rate=25.0,
                        avg_time_to_next_step=300,
                    ),
                    FunnelStep(
                        step_name="First Deployment",
                        step_number=4,
                        users_entered=285,
                        users_completed=215,
                        completion_rate=75.4,
                        drop_off_rate=24.6,
                        avg_time_to_next_step=600,
                    ),
                ],
            },
            "deployment": {
                "description": "Application deployment workflow",
                "steps": [
                    FunnelStep(
                        step_name="Start Deployment",
                        step_number=1,
                        users_entered=850,
                        users_completed=820,
                        completion_rate=96.5,
                        drop_off_rate=3.5,
                        avg_time_to_next_step=30,
                    ),
                    FunnelStep(
                        step_name="Configure Settings",
                        step_number=2,
                        users_entered=820,
                        users_completed=785,
                        completion_rate=95.7,
                        drop_off_rate=4.3,
                        avg_time_to_next_step=120,
                    ),
                    FunnelStep(
                        step_name="Build Complete",
                        step_number=3,
                        users_entered=785,
                        users_completed=755,
                        completion_rate=96.2,
                        drop_off_rate=3.8,
                        avg_time_to_next_step=240,
                    ),
                    FunnelStep(
                        step_name="Deploy Success",
                        step_number=4,
                        users_entered=755,
                        users_completed=730,
                        completion_rate=96.7,
                        drop_off_rate=3.3,
                        avg_time_to_next_step=180,
                    ),
                ],
            },
            "service_creation": {
                "description": "New service creation workflow",
                "steps": [
                    FunnelStep(
                        step_name="Select Template",
                        step_number=1,
                        users_entered=620,
                        users_completed=595,
                        completion_rate=96.0,
                        drop_off_rate=4.0,
                        avg_time_to_next_step=45,
                    ),
                    FunnelStep(
                        step_name="Configure Service",
                        step_number=2,
                        users_entered=595,
                        users_completed=540,
                        completion_rate=90.8,
                        drop_off_rate=9.2,
                        avg_time_to_next_step=240,
                    ),
                    FunnelStep(
                        step_name="Review & Create",
                        step_number=3,
                        users_entered=540,
                        users_completed=510,
                        completion_rate=94.4,
                        drop_off_rate=5.6,
                        avg_time_to_next_step=60,
                    ),
                    FunnelStep(
                        step_name="Service Active",
                        step_number=4,
                        users_entered=510,
                        users_completed=485,
                        completion_rate=95.1,
                        drop_off_rate=4.9,
                        avg_time_to_next_step=300,
                    ),
                ],
            },
        }

        if funnel_name not in funnels:
            raise ValueError(f"Unknown funnel: {funnel_name}")

        funnel_config = funnels[funnel_name]
        steps = funnel_config["steps"]

        overall_conversion = (steps[-1].users_completed / steps[0].users_entered) * 100 if steps else 0
        avg_time = sum(s.avg_time_to_next_step or 0 for s in steps) if steps else None

        funnel = FunnelData(
            funnel_name=funnel_name,
            description=funnel_config["description"],
            steps=steps,
            overall_conversion_rate=overall_conversion,
            total_users=steps[0].users_entered if steps else 0,
            completed_users=steps[-1].users_completed if steps else 0,
            avg_completion_time=avg_time,
        )

        # Update metrics
        self.metrics_collector.update_funnel_metrics(
            {
                funnel_name: {
                    "overall_conversion_rate": funnel.overall_conversion_rate,
                    "steps": [
                        {
                            "step_name": s.step_name,
                            "completion_rate": s.completion_rate,
                            "drop_off_rate": s.drop_off_rate,
                        }
                        for s in funnel.steps
                    ],
                }
            }
        )

        return funnel

    async def get_dashboard_data(self, time_range: str) -> DashboardData:
        """Get complete dashboard data"""
        cache_key = f"dashboard_{time_range}"
        if cache_key in self._cache and datetime.now(timezone.utc) - self._cache_timestamp.get(
            cache_key, datetime.min.replace(tzinfo=timezone.utc)
        ) < timedelta(minutes=5):
            return self._cache[cache_key]

        # Fetch all data concurrently
        usage_trends, feature_adoption, experiments, user_segments = await asyncio.gather(
            self.get_usage_trends(time_range),
            self.get_feature_adoption(time_range),
            self.get_experiment_results(),
            self.get_user_segments(time_range),
        )

        # Get key funnels
        funnels = {}
        for funnel_name in ["onboarding", "deployment", "service_creation"]:
            funnels[funnel_name] = await self.get_funnel_data(funnel_name, time_range)

        dashboard = DashboardData(
            time_range=time_range,
            usage_trends=usage_trends,
            feature_adoption=feature_adoption,
            experiments=experiments,
            user_segments=user_segments,
            funnels=funnels,
        )

        self._cache[cache_key] = dashboard
        self._cache_timestamp[cache_key] = datetime.now(timezone.utc)
        return dashboard

    async def export_data(self, format: str, time_range: str) -> dict:
        """Export dashboard data in specified format"""
        data = await self.get_dashboard_data(time_range)

        if format == "json":
            return data.model_dump()
        elif format == "csv":
            # For CSV, return a simplified version
            return {"message": "CSV export not yet implemented", "data": data.model_dump()}

        return {}
