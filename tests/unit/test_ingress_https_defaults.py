"""The ingress controller redirects to HTTPS and sends HSTS by default (#2854, AC1)."""

from pathlib import Path

import pytest
import yaml

APPLICATION = Path(__file__).parents[2] / "platform/apps/ingress-nginx/ingress-nginx-application.yaml"


@pytest.mark.parametrize(
    ("setting", "expected"),
    [
        ("ssl-redirect", "true"),
        ("hsts", "true"),
        # Browsers remember HSTS, so it starts at one day: a mistake must expire quickly.
        ("hsts-max-age", "86400"),
        ("hsts-include-subdomains", "false"),
        # Would also redirect hosts with no certificate, such as Argo CD on k3s-lan.
        ("force-ssl-redirect", "false"),
    ],
)
def test_controller_setting(setting: str, expected: str) -> None:
    application = yaml.safe_load(APPLICATION.read_text())
    config = application["spec"]["source"]["helm"]["valuesObject"]["controller"]["config"]
    assert config.get(setting) == expected
