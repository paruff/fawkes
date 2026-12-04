"""Common exceptions for Fawkes services."""

from typing import Any


class FawkesError(Exception):
    """Base exception for all Fawkes service errors."""

    def __init__(self, message: str, details: dict[str, Any] | None = None):
        super().__init__(message)
        self.message = message
        self.details = details or {}


class ConfigurationError(FawkesError):
    """Raised when service configuration is invalid."""

    def __init__(self, message: str, details: dict[str, Any] | None = None):
        super().__init__(f"Configuration error: {message}", details)


class ValidationError(FawkesError):
    """Raised when input validation fails."""

    def __init__(self, message: str, details: dict[str, Any] | None = None):
        super().__init__(f"Validation error: {message}", details)


class NotFoundError(FawkesError):
    """Raised when a resource is not found."""

    def __init__(self, resource: str, identifier: str):
        super().__init__(f"{resource} not found: {identifier}", {"resource": resource, "identifier": identifier})


class ConflictError(FawkesError):
    """Raised when a resource conflict occurs."""

    def __init__(self, message: str, details: dict[str, Any] | None = None):
        super().__init__(f"Conflict: {message}", details)


class ExternalServiceError(FawkesError):
    """Raised when an external service call fails."""

    def __init__(self, service: str, message: str, details: dict[str, Any] | None = None):
        super().__init__(f"External service error ({service}): {message}", {"service": service, **(details or {})})


class UnauthorizedError(FawkesError):
    """Raised when authentication fails."""

    def __init__(self, message: str = "Unauthorized"):
        super().__init__(message)


class ForbiddenError(FawkesError):
    """Raised when authorization fails."""

    def __init__(self, message: str = "Forbidden"):
        super().__init__(message)
