"""No ADMIN_TOKEN means no admin access, never a public default."""

from pathlib import Path
from unittest.mock import patch

import pytest
from app import main
from app.main import verify_admin_token
from fastapi import HTTPException


async def test_unconfigured_token_rejects_everything():
    with patch("app.main.ADMIN_TOKEN", ""):
        for header in ("Bearer admin-secret-token", "Bearer "):
            with pytest.raises(HTTPException) as error:
                await verify_admin_token(header)
            assert error.value.status_code == 503


def test_there_is_no_default_token():
    assert "admin-secret-token" not in Path(main.__file__).read_text()


async def test_the_configured_token_is_accepted_and_others_refused():
    with patch("app.main.ADMIN_TOKEN", "s3cret"):
        assert await verify_admin_token("Bearer s3cret") == "s3cret"
        with pytest.raises(HTTPException) as error:
            await verify_admin_token("Bearer wrong")
        assert error.value.status_code == 403
