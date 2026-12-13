"""GitHub reaches the Tekton push listener over HTTPS at hooks.platform.ufawkes.dev (#3055, option A)."""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
DOCS = list(yaml.safe_load_all((ROOT / "platform/apps/tekton/eventlistener-github-skeleton.yaml").read_text()))
HOST = "hooks.platform.ufawkes.dev"


def _ingress(name: str) -> dict:
    return next(d for d in DOCS if d and d["kind"] == "Ingress" and d["metadata"]["name"] == name)


def test_webhook_host_serves_tls_from_letsencrypt_and_redirects_http() -> None:
    ingress = _ingress("github-push-listener-tls")
    annotations = ingress["metadata"]["annotations"]
    assert annotations["cert-manager.io/cluster-issuer"] == "letsencrypt-prod"
    assert annotations["nginx.ingress.kubernetes.io/ssl-redirect"] == "true"
    spec = ingress["spec"]
    assert [tls["hosts"] for tls in spec["tls"]] == [[HOST]]
    assert spec["tls"][0]["secretName"]
    assert [rule["host"] for rule in spec["rules"]] == [HOST]


def test_webhook_host_routes_only_the_signed_webhook_path_to_the_listener() -> None:
    (rule,) = _ingress("github-push-listener-tls")["spec"]["rules"]
    (path,) = rule["http"]["paths"]
    assert (path["path"], path["pathType"]) == ("/tekton-webhook", "Exact")
    assert path["backend"]["service"] == {"name": "el-github-push-listener", "port": {"number": 8080}}


def test_webhook_host_keeps_the_same_source_ranges_and_rate_limits_as_the_ip_route() -> None:
    """The TLS route must not be a wider door than the one it replaces."""
    plain = _ingress("github-push-listener")["metadata"]["annotations"]
    tls = _ingress("github-push-listener-tls")["metadata"]["annotations"]
    # An annotation key is "<domain>/<name>"; keep the ingress-nginx ones except ssl-redirect, which differs on purpose.
    kept = [
        key
        for key in plain
        if key.partition("/")[0] == "nginx.ingress.kubernetes.io" and key != "nginx.ingress.kubernetes.io/ssl-redirect"
    ]
    assert "nginx.ingress.kubernetes.io/whitelist-source-range" in kept
    assert {key: tls.get(key) for key in kept} == {key: plain[key] for key in kept}
