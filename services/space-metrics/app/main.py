"""
SPACE Metrics Collection Service

FastAPI-based service for collecting and exposing SPACE framework metrics
for Developer Experience measurement.
"""

import hmac
import logging
import os
from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone
from typing import Literal, Optional

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.responses import PlainTextResponse

from .collectors import (
    collect_activity_metrics,
    collect_communication_metrics,
    collect_efficiency_metrics,
    collect_performance_metrics,
    collect_satisfaction_metrics,
)
from .database import get_db_session, init_db
from .metrics import (
    calculate_devex_health_score,
    expose_prometheus_metrics,
)
from .models import (
    SpaceEfficiency,
)
from .schemas import (
    ActivityMetrics,
    CommunicationMetrics,
    EfficiencyMetrics,
    FrictionLogRequest,
    PerformanceMetrics,
    PulseSurveyRequest,
    SatisfactionMetrics,
    SpaceMetricsResponse,
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# No default: without it the write routes refuse every request.
API_TOKEN = os.getenv("SPACE_METRICS_TOKEN", "")


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Initialize and cleanup application lifecycle"""
    # Startup
    logger.info("Starting SPACE Metrics Service")
    await init_db()
    logger.info("Database initialized")

    yield

    # Shutdown
    logger.info("Shutting down SPACE Metrics Service")


app = FastAPI(
    title="SPACE Metrics Service",
    description="Developer Experience metrics collection using SPACE framework",
    version="1.0.0",
    lifespan=lifespan,
)


# Callers get no internals (queries, hosts); the log line above each raise has them.
INTERNAL_ERROR = "Internal server error"

TimeRange = Literal["24h", "7d", "30d", "90d"]
TIME_RANGES: dict[str, timedelta] = {
    "24h": timedelta(hours=24),
    "7d": timedelta(days=7),
    "30d": timedelta(days=30),
    "90d": timedelta(days=90),
}


def _to_naive_utc(dt: datetime) -> datetime:
    """Convert timezone-aware datetime to naive UTC for asyncpg compatibility.

    asyncpg refuses timezone-aware datetimes for TIMESTAMP WITHOUT TIME ZONE columns.
    The UtcDateTime TypeDecorator handles this for model attributes, but query
    parameters passed directly to SQLAlchemy filters bypass it. This helper ensures
    we pass naive UTC to all queries.
    """
    if dt.tzinfo is not None:
        return dt.astimezone(timezone.utc).replace(tzinfo=None)
    return dt


def verify_api_token(authorization: str | None = Header(None)) -> None:
    """Require the shared bearer token on the routes that store data."""
    if not API_TOKEN:
        logger.error("SPACE_METRICS_TOKEN is not configured, refusing writes")
        raise HTTPException(status_code=503, detail="API token is not configured")
    if not hmac.compare_digest((authorization or "").encode(), f"Bearer {API_TOKEN}".encode()):
        raise HTTPException(status_code=401, detail="Missing or invalid API token")


@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "service": "space-metrics",
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@app.get("/metrics", response_class=PlainTextResponse)
async def prometheus_metrics():
    """Expose Prometheus metrics"""
    try:
        metrics = await expose_prometheus_metrics()
        return PlainTextResponse(content=metrics, media_type="text/plain")
    except Exception as e:
        logger.error(f"Error exposing metrics: {e}")
        raise HTTPException(status_code=500, detail="Error exposing metrics")


@app.get("/api/v1/metrics/space", response_model=SpaceMetricsResponse)
async def get_space_metrics(time_range: TimeRange = "30d") -> SpaceMetricsResponse:
    """
    Get all SPACE dimension metrics (aggregated)

    time_range: Time range for metrics (24h, 7d, 30d, 90d)
    """
    try:
        now = _to_naive_utc(datetime.now(timezone.utc))
        start_time = _to_naive_utc(now - TIME_RANGES[time_range])

        async with get_db_session() as session:
            # Collect metrics from each dimension
            satisfaction = await collect_satisfaction_metrics(session, start_time, now)
            performance = await collect_performance_metrics(session, start_time, now)
            activity = await collect_activity_metrics(session, start_time, now)
            communication = await collect_communication_metrics(session, start_time, now)
            efficiency = await collect_efficiency_metrics(session, start_time, now)

            # Calculate overall health score
            health_score = calculate_devex_health_score(satisfaction, performance, activity, communication, efficiency)

            return SpaceMetricsResponse(
                satisfaction=satisfaction,
                performance=performance,
                activity=activity,
                communication=communication,
                efficiency=efficiency,
                health_score=health_score,
                time_range=time_range,
                timestamp=now,
            )
    except Exception as e:
        logger.error(f"Error getting SPACE metrics: {e}")
        raise HTTPException(status_code=500, detail=INTERNAL_ERROR)


@app.get("/api/v1/metrics/space/satisfaction", response_model=SatisfactionMetrics)
async def get_satisfaction_metrics(time_range: TimeRange = "30d"):
    """Get satisfaction dimension metrics"""
    try:
        now = _to_naive_utc(datetime.now(timezone.utc))
        start_time = _to_naive_utc(now - TIME_RANGES[time_range])

        async with get_db_session() as session:
            metrics = await collect_satisfaction_metrics(session, start_time, now)
            return metrics
    except Exception as e:
        logger.error(f"Error getting satisfaction metrics: {e}")
        raise HTTPException(status_code=500, detail=INTERNAL_ERROR)


@app.get("/api/v1/metrics/space/performance", response_model=PerformanceMetrics)
async def get_performance_metrics(time_range: TimeRange = "30d"):
    """Get performance dimension metrics"""
    try:
        now = _to_naive_utc(datetime.now(timezone.utc))
        start_time = _to_naive_utc(now - TIME_RANGES[time_range])

        async with get_db_session() as session:
            metrics = await collect_performance_metrics(session, start_time, now)
            return metrics
    except Exception as e:
        logger.error(f"Error getting performance metrics: {e}")
        raise HTTPException(status_code=500, detail=INTERNAL_ERROR)


@app.get("/api/v1/metrics/space/activity", response_model=ActivityMetrics)
async def get_activity_metrics(time_range: TimeRange = "30d"):
    """Get activity dimension metrics"""
    try:
        now = _to_naive_utc(datetime.now(timezone.utc))
        start_time = _to_naive_utc(now - TIME_RANGES[time_range])

        async with get_db_session() as session:
            metrics = await collect_activity_metrics(session, start_time, now)
            return metrics
    except Exception as e:
        logger.error(f"Error getting activity metrics: {e}")
        raise HTTPException(status_code=500, detail=INTERNAL_ERROR)


@app.get("/api/v1/metrics/space/communication", response_model=CommunicationMetrics)
async def get_communication_metrics(time_range: TimeRange = "30d"):
    """Get communication dimension metrics"""
    try:
        now = _to_naive_utc(datetime.now(timezone.utc))
        start_time = _to_naive_utc(now - TIME_RANGES[time_range])

        async with get_db_session() as session:
            metrics = await collect_communication_metrics(session, start_time, now)
            return metrics
    except Exception as e:
        logger.error(f"Error getting communication metrics: {e}")
        raise HTTPException(status_code=500, detail=INTERNAL_ERROR)


@app.get("/api/v1/metrics/space/efficiency", response_model=EfficiencyMetrics)
async def get_efficiency_metrics(time_range: TimeRange = "30d"):
    """Get efficiency dimension metrics"""
    try:
        now = _to_naive_utc(datetime.now(timezone.utc))
        start_time = _to_naive_utc(now - TIME_RANGES[time_range])

        async with get_db_session() as session:
            metrics = await collect_efficiency_metrics(session, start_time, now)
            return metrics
    except Exception as e:
        logger.error(f"Error getting efficiency metrics: {e}")
        raise HTTPException(status_code=500, detail=INTERNAL_ERROR)


@app.post("/api/v1/friction/log", dependencies=[Depends(verify_api_token)])
async def log_friction_incident(request: FrictionLogRequest):
    """Log a friction incident"""
    try:
        async with get_db_session() as session:
            # Create efficiency record with friction incident
            efficiency = SpaceEfficiency(
                timestamp=_to_naive_utc(datetime.now(timezone.utc)),
                friction_incidents=1,
                friction_details=request.dict(),
            )
            session.add(efficiency)
            await session.commit()

            return {
                "status": "success",
                "message": "Friction incident logged",
                "id": efficiency.id,
            }
    except Exception as e:
        logger.error(f"Error logging friction: {e}")
        raise HTTPException(status_code=500, detail=INTERNAL_ERROR)


@app.post("/api/v1/surveys/pulse/submit", dependencies=[Depends(verify_api_token)])
async def submit_pulse_survey(request: PulseSurveyRequest):
    """Submit pulse survey response"""
    try:
        async with get_db_session() as session:
            # Create efficiency record with flow state and valuable work
            efficiency = SpaceEfficiency(
                timestamp=_to_naive_utc(datetime.now(timezone.utc)),
                flow_state_days=request.flow_state_days,
                valuable_work_percentage=request.valuable_work_percentage,
                friction_incidents=1 if request.friction_experienced else 0,
                cognitive_load_avg=request.cognitive_load,
            )
            session.add(efficiency)
            await session.commit()

            return {
                "status": "success",
                "message": "Pulse survey submitted",
            }
    except Exception as e:
        logger.error(f"Error submitting pulse survey: {e}")
        raise HTTPException(status_code=500, detail=INTERNAL_ERROR)


@app.get("/api/v1/metrics/space/health")
async def get_devex_health():
    """Get overall DevEx health score"""
    try:
        now = _to_naive_utc(datetime.now(timezone.utc))
        start_time = _to_naive_utc(now - timedelta(days=30))

        async with get_db_session() as session:
            satisfaction = await collect_satisfaction_metrics(session, start_time, now)
            performance = await collect_performance_metrics(session, start_time, now)
            activity = await collect_activity_metrics(session, start_time, now)
            communication = await collect_communication_metrics(session, start_time, now)
            efficiency = await collect_efficiency_metrics(session, start_time, now)

            health_score = calculate_devex_health_score(satisfaction, performance, activity, communication, efficiency)

            return {
                "health_score": health_score,
                "timestamp": now,
                "status": "excellent" if health_score >= 80 else "good" if health_score >= 60 else "needs_improvement",
            }
    except Exception as e:
        logger.error(f"Error calculating health score: {e}")
        raise HTTPException(status_code=500, detail=INTERNAL_ERROR)


if __name__ == "__main__":
    import uvicorn

    uvicorn.run(app, host="0.0.0.0", port=8000)
