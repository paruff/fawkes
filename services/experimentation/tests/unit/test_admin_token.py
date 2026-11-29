"""No ADMIN_TOKEN means no admin access, never a public default."""

import pytest
from app.main import verify_admin_token
from fastapi import HTTPException


def test_unconfigured_token_rejects_the_old_default(monkeypatch):
    monkeypatch.delenv("ADMIN_TOKEN", raising=False)
    with pytest.raises(HTTPException) as error:
        verify_admin_token("Bearer dev-admin-token")
    assert error.value.status_code == 503


def test_the_configured_token_is_accepted_and_others_refused(monkeypatch):
    monkeypatch.setenv("ADMIN_TOKEN", "s3cret")
    assert verify_admin_token("Bearer s3cret") is True
    with pytest.raises(HTTPException) as error:
        verify_admin_token("Bearer wrong")
    assert error.value.status_code == 401
