"""Health check utilities for Fawkes services."""

from dataclasses import dataclass
from enum import Enum
from typing import Any

from sqlalchemy import text


class HealthStatus(str, Enum):
    """Health status values."""

    HEALTHY = "healthy"
    DEGRADED = "degraded"
    UNHEALTHY = "unhealthy"


@dataclass
class HealthCheck:
    """Individual health check result."""

    name: str
    status: HealthStatus
    message: str | None = None
    details: dict[str, Any] | None = None

    def to_dict(self) -> dict[str, Any]:
        result: dict[str, Any] = {"name": self.name, "status": self.status.value}
        if self.message:
            result["message"] = self.message
        if self.details:
            result["details"] = self.details
        return result


@dataclass
class ServiceHealth:
    """Overall service health response."""

    status: HealthStatus
    service: str
    version: str
    checks: list[HealthCheck]

    def to_dict(self) -> dict[str, Any]:
        return {
            "status": self.status.value,
            "service": self.service,
            "version": self.version,
            "checks": [check.to_dict() for check in self.checks],
        }

    @classmethod
    def healthy(cls, service: str, version: str, checks: list[HealthCheck] | None = None) -> "ServiceHealth":
        return cls(
            status=HealthStatus.HEALTHY,
            service=service,
            version=version,
            checks=checks or [],
        )

    @classmethod
    def degraded(cls, service: str, version: str, checks: list[HealthCheck]) -> "ServiceHealth":
        return cls(
            status=HealthStatus.DEGRADED,
            service=service,
            version=version,
            checks=checks,
        )

    @classmethod
    def unhealthy(cls, service: str, version: str, checks: list[HealthCheck]) -> "ServiceHealth":
        return cls(
            status=HealthStatus.UNHEALTHY,
            service=service,
            version=version,
            checks=checks,
        )


async def check_database(engine) -> HealthCheck:
    """Check database connectivity."""
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        return HealthCheck(name="database", status=HealthStatus.HEALTHY, message="Connected")
    except Exception as e:
        return HealthCheck(name="database", status=HealthStatus.UNHEALTHY, message=str(e))


async def check_redis(redis_client) -> HealthCheck:
    """Check Redis connectivity."""
    try:
        await redis_client.ping()
        return HealthCheck(name="redis", status=HealthStatus.HEALTHY, message="Connected")
    except Exception as e:
        return HealthCheck(name="redis", status=HealthStatus.UNHEALTHY, message=str(e))


async def check_http_service(url: str, timeout: float = 5.0) -> HealthCheck:
    """Check HTTP service availability."""
    import httpx

    try:
        async with httpx.AsyncClient(timeout=timeout) as client:
            response = await client.get(url)
            if response.status_code < 500:
                return HealthCheck(name="http", status=HealthStatus.HEALTHY, message=f"HTTP {response.status_code}")
            return HealthCheck(name="http", status=HealthStatus.DEGRADED, message=f"HTTP {response.status_code}")
    except Exception as e:
        return HealthCheck(name="http", status=HealthStatus.UNHEALTHY, message=str(e))
