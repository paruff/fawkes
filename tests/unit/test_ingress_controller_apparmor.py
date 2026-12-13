"""ingress-nginx's controller runs AppArmor Unconfined, and keeps the chart's other hardening.

On Ubuntu 26.04 (kernel 7.0) nodes such as k3s-lan's lima-k3s-server, the runtime's default
AppArmor profile stops the controller signalling its nginx master: every reload fails with
"kill(16, 1) failed (13: Permission denied)" and the pod never becomes ready.

Setting controller.containerSecurityContext replaces the chart's whole default context
(chart 4.15.1, _helpers.tpl), so the chart's hardening must be restated here, not lost.
"""

from pathlib import Path

import yaml

APP = Path(__file__).resolve().parents[2] / "platform" / "apps" / "ingress-nginx" / "ingress-nginx-application.yaml"


def _controller_security_context() -> dict:
    values = yaml.safe_load(APP.read_text())["spec"]["source"]["helm"]["valuesObject"]
    return values["controller"].get("containerSecurityContext", {})


def test_controller_apparmor_is_unconfined() -> None:
    assert _controller_security_context().get("appArmorProfile") == {"type": "Unconfined"}


def test_controller_keeps_the_chart_hardening() -> None:
    ctx = _controller_security_context()
    assert ctx.get("runAsNonRoot") is True
    assert ctx.get("runAsUser") == 101
    assert ctx.get("runAsGroup") == 82
    assert ctx.get("allowPrivilegeEscalation") is False
    assert ctx.get("seccompProfile") == {"type": "RuntimeDefault"}
    assert ctx.get("capabilities") == {"drop": ["ALL"], "add": ["NET_BIND_SERVICE"]}
