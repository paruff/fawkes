"""Code shared by Fawkes services (ADR-039).

This package provides common utilities for all Fawkes Python services.
In the planned monolith architecture (ADR-039), this will be the shared
library for `fawkes-telemetry-engine` and `fawkes-devex-service`.

Currently used by 17 individual services.
"""

from .config import ServiceSettings
from .database import Database
from .exceptions import (
    ConfigurationError,
    ConflictError,
    ExternalServiceError,
    FawkesError,
    ForbiddenError,
    NotFoundError,
    UnauthorizedError,
    ValidationError,
)
from .health import (
    HealthCheck,
    HealthStatus,
    ServiceHealth,
    check_database,
    check_http_service,
    check_redis,
)
from .logging import LOG_FORMAT, configure_logging
from .metrics import add_metrics_route
from .pagination import PageParams, PaginatedResponse, paginate

__all__ = [
    "LOG_FORMAT",
    "ConfigurationError",
    "ConflictError",
    "Database",
    "ExternalServiceError",
    "FawkesError",
    "ForbiddenError",
    "HealthCheck",
    "HealthStatus",
    "NotFoundError",
    "PageParams",
    "PaginatedResponse",
    "ServiceHealth",
    "ServiceSettings",
    "UnauthorizedError",
    "ValidationError",
    "add_metrics_route",
    "check_database",
    "check_http_service",
    "check_redis",
    "configure_logging",
    "paginate",
]
