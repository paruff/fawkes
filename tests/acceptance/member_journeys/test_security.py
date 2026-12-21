"""Steps for security.feature (AC-BETA-06) against a dev cluster.

The image signature check needs cosign and the pipeline's public key, as the Security plane does.
"""

from __future__ import annotations

import sys
from pathlib import Path

from pytest_bdd import parsers, scenarios, then

sys.path.insert(0, str(Path(__file__).parent))
import security

scenarios("security.feature")

# The placeholder search reads platform/apps/ in the checkout; the plane runs it whatever the service.
PLACEHOLDER_SERVICE = ("python-fawkes-path", "staging")


@then("every ExternalSecret on the cluster is synced")
def external_secrets_synced() -> None:
    result = security.external_secrets_synced()
    assert result.returncode == 0, f"not every ExternalSecret is synced:\n{result.stdout[-2000:]}"


@then("no platform manifest holds a CHANGE_ME placeholder")
def no_placeholders() -> None:
    ok, message = security.passed(security.security_plane(*PLACEHOLDER_SERVICE), "No Placeholder Credentials")
    assert ok, message


@then(parsers.parse('the image "{path}" runs in production is signed by the Fawkes pipeline'))
def image_signed(path: str) -> None:
    ok, message = security.passed(security.security_plane(path, "prod"), "Live Image Signature")
    assert ok, f"{path} in prod: {message}"
