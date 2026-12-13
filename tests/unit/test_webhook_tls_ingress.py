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


def test_the_listener_has_no_plain_http_route() -> None:
    """The bare-IP route is gone (#3055): the only way to the listener is the TLS host."""
    ingresses = [d for d in DOCS if d and d["kind"] == "Ingress"]
    assert [i["metadata"]["name"] for i in ingresses] == ["github-push-listener-tls"]
    for ingress in ingresses:
        assert all("host" in rule for rule in ingress["spec"]["rules"])
        assert ingress["metadata"]["annotations"]["nginx.ingress.kubernetes.io/ssl-redirect"] == "true"


def test_webhook_host_is_only_open_to_github_and_rate_limited() -> None:
    """The TLS route is the only door, so it must carry the allowlist and the limits itself."""
    annotations = _ingress("github-push-listener-tls")["metadata"]["annotations"]
    prefix = "nginx.ingress.kubernetes.io/"
    assert "140.82.112.0/20" in annotations[prefix + "whitelist-source-range"].split(",")
    for name in ("limit-rpm", "limit-connections", "proxy-body-size"):
        assert annotations[prefix + name]
