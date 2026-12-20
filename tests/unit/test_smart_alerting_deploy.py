"""smart-alerting is deployed with its own Redis and an OpenBao-backed token (#2352)."""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
K8S = ROOT / "services/smart-alerting/k8s"
APP = ROOT / "platform/apps/smart-alerting/smart-alerting-application.yaml"


def _docs(path: Path) -> list[dict]:
    return [d for d in yaml.safe_load_all(path.read_text()) if d]


def _k8s_docs() -> list[dict]:
    return [d for f in sorted(K8S.glob("*.yaml")) for d in _docs(f)]


def test_application_is_active_and_registered() -> None:
    assert APP.exists()
    assert not (ROOT / "platform/apps-deferred/smart-alerting-application.yaml").exists()
    assert (
        "platform/apps/smart-alerting/smart-alerting-application.yaml"
        in (ROOT / "platform/bootstrap/path-based-applications.yaml").read_text()
    )
    app = _docs(APP)[0]
    assert app["spec"]["source"]["path"] == "services/smart-alerting/k8s"


def test_no_secret_value_is_kept_in_git() -> None:
    # The token comes from OpenBao through External Secrets (platform/apps/openbao-secrets).
    assert not [d for d in _k8s_docs() if d["kind"] == "Secret"]
    store = (ROOT / "scripts/store-secrets.sh").read_text()
    assert "store fawkes smart-alerting-secrets " in store


def test_redis_service_exists_where_the_app_expects_it() -> None:
    docs = _k8s_docs()
    (service,) = [d for d in docs if d["kind"] == "Service" and d["metadata"]["name"] == "redis"]
    assert service["metadata"]["namespace"] == "fawkes"
    assert [p["port"] for p in service["spec"]["ports"]] == [6379]
    env = {
        e["name"]: e.get("value")
        for d in docs
        if d["kind"] == "Deployment"
        for e in d["spec"]["template"]["spec"]["containers"][0].get("env", [])
    }
    assert env["REDIS_HOST"] == "redis"


def test_redis_is_pinned_and_hardened() -> None:
    (dep,) = [d for d in _k8s_docs() if d["kind"] == "Deployment" and d["metadata"]["name"] == "redis"]
    pod = dep["spec"]["template"]["spec"]
    (container,) = pod["containers"]
    assert container["image"] == "valkey/valkey:9.2.2-alpine"  # BSD-licensed; Redis 8 is AGPL
    assert pod["securityContext"]["runAsNonRoot"] is True
    sc = container["securityContext"]
    assert sc["readOnlyRootFilesystem"] is True and sc["allowPrivilegeEscalation"] is False
    assert sc["capabilities"] == {"drop": ["ALL"]}
    assert {"requests", "limits"} <= set(container["resources"])


def test_the_pod_fails_closed_without_the_api_token() -> None:
    # An optional reference would start the service with auth off whenever the Secret is late.
    (dep,) = [d for d in _k8s_docs() if d["kind"] == "Deployment" and d["metadata"]["name"] == "smart-alerting"]
    env = {e["name"]: e for e in dep["spec"]["template"]["spec"]["containers"][0]["env"]}
    ref = env["ALERTING_API_TOKEN"]["valueFrom"]["secretKeyRef"]
    assert (ref["name"], ref["key"]) == ("smart-alerting-secrets", "alerting-api-token")
    assert not ref.get("optional", False)


def test_the_generated_secret_has_no_empty_value() -> None:
    # store-secrets.sh refuses to store an empty value; the channel keys are optional in the Deployment.
    import json
    import re
    import subprocess

    script = (ROOT / "scripts/store-secrets.sh").read_text()
    func = re.search(r"^smart_alerting_secrets\(\) \{.*?^\}", script, re.MULTILINE | re.DOTALL)
    assert func, "smart_alerting_secrets is missing"
    out = subprocess.run(
        ["bash", "-c", 'rand() { printf "%0*d" "$((2 * $1))" 7; }\n' + func.group(0) + "\nsmart_alerting_secrets"],
        check=True,
        capture_output=True,
        text=True,
    ).stdout
    data = json.loads(out)
    assert data["alerting-api-token"]
    assert all(data.values()), data


def test_a_local_host_is_not_issued_by_a_public_acme_issuer() -> None:
    """Let's Encrypt refuses `.local` names, so its certificate never issued (#3134); use the internal issuer."""
    for ingress in [d for d in _k8s_docs() if d["kind"] == "Ingress"]:
        hosts = [h for t in ingress["spec"].get("tls", []) for h in t["hosts"]]
        if any(h.endswith(".local") for h in hosts):
            assert ingress["metadata"]["annotations"]["cert-manager.io/cluster-issuer"] == "selfsigned-issuer"


def test_smart_alerting_has_no_ingress() -> None:
    """Its API has no sign-in, so it is reached in-cluster or by port-forward, not through the public LB (#3052)."""
    assert not [d for d in _k8s_docs() if d["kind"] == "Ingress"]
