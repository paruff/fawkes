"""ingress-nginx runs without its separate default backend (#3506).

The chart's image for it, registry.k8s.io/defaultbackend-amd64, is built for amd64 only, so it
cannot run on arm64 nodes. The controller answers unmatched requests with its own 404.
"""

from pathlib import Path

import yaml

INGRESS = Path(__file__).resolve().parents[2] / "platform" / "apps" / "ingress-nginx"


def test_the_custom_default_backend_is_off() -> None:
    app = yaml.safe_load((INGRESS / "ingress-nginx-application.yaml").read_text())
    values = app["spec"]["source"]["helm"]["valuesObject"]
    assert values["defaultBackend"] == {"enabled": False}


def test_validation_does_not_expect_the_default_backend() -> None:
    text = (INGRESS / "validate.sh").read_text()
    assert "default-backend" not in text
    assert "defaultbackend" not in text
