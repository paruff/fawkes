"""A route that uses the blocking SQLAlchemy session must be a plain def, so FastAPI runs it in a thread."""

import inspect

from app.database import get_db
from app.main import app
from fastapi.routing import APIRoute


def test_no_async_route_uses_the_blocking_session() -> None:
    blocking = [
        f"{sorted(route.methods)} {route.path}"
        for route in app.routes
        if isinstance(route, APIRoute)
        and any(dependency.call is get_db for dependency in route.dependant.dependencies)
        and inspect.iscoroutinefunction(route.endpoint)
    ]
    assert blocking == []
