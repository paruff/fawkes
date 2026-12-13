import pytest
from app import main


@pytest.fixture
def auth(monkeypatch: pytest.MonkeyPatch) -> dict[str, str]:
    """Configure the write token and return the header that carries it."""
    monkeypatch.setattr(main, "API_TOKEN", "s3cret")
    return {"Authorization": "Bearer s3cret"}
