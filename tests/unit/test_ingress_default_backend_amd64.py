"""ingress-nginx's default backend runs only on amd64 nodes (ADR-041).

Its image, registry.k8s.io/defaultbackend-amd64, is built for amd64 only. On k3s-lan it
landed on the arm64 control plane and crash-looped with "exec format error".
"""

from pathlib import Path

import yaml

APP = Path(__file__).resolve().parents[2] / "platform" / "apps" / "ingress-nginx" / "ingress-nginx-application.yaml"


def test_default_backend_is_pinned_to_amd64() -> None:
    values = yaml.safe_load(APP.read_text())["spec"]["source"]["helm"]["valuesObject"]
    backend = values["defaultBackend"]
    assert backend["enabled"] is True
    assert backend["nodeSelector"] == {"kubernetes.io/arch": "amd64"}
