"""Unit tests for the shared bearer-token check on /api/v1/* routes.

smart-alerting is exposed externally via k8s/ingress.yaml
(smart-alerting.fawkes.local) - these tests guard against the AUD-2
regression (alert ingestion/acknowledge/resolve/suppression-rule endpoints
reachable with no auth at all).
"""

import pytest
from app import main
from fastapi import HTTPException


@pytest.fixture
def with_token(monkeypatch):
    """Set ALERTING_API_TOKEN on the already-imported module (no reload -
    main.py registers Prometheus metrics at module level, and reloading
    re-registers them into the same global CollectorRegistry)."""
    monkeypatch.setattr(main, "ALERTING_API_TOKEN", "test-token-123")


def test_missing_authorization_header_rejected(with_token):
    with pytest.raises(HTTPException) as exc_info:
        main.verify_api_token(authorization=None)
    assert exc_info.value.status_code == 401


def test_malformed_authorization_header_rejected(with_token):
    with pytest.raises(HTTPException) as exc_info:
        main.verify_api_token(authorization="test-token-123")  # missing "Bearer " prefix
    assert exc_info.value.status_code == 401


def test_wrong_token_rejected(with_token):
    with pytest.raises(HTTPException) as exc_info:
        main.verify_api_token(authorization="Bearer wrong-token")
    assert exc_info.value.status_code == 401


def test_correct_token_accepted(with_token):
    main.verify_api_token(authorization="Bearer test-token-123")  # does not raise


def test_refuses_when_token_not_configured(monkeypatch):
    """A missing token must fail closed, not disable auth."""
    monkeypatch.setattr(main, "ALERTING_API_TOKEN", "")
    with pytest.raises(HTTPException) as exc_info:
        main.verify_api_token(authorization=None)
    assert exc_info.value.status_code == 503


def test_non_ascii_token_is_rejected_with_401_not_a_server_error(with_token):
    """hmac.compare_digest raises TypeError on a non-ASCII str, which would surface as a 500."""
    with pytest.raises(HTTPException) as exc_info:
        main.verify_api_token(authorization="Bearer café")
    assert exc_info.value.status_code == 401
