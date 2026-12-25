"""The Prometheus stack is running and scraping, Alertmanager is not exposed and Grafana only over HTTPS, on the cluster kubectl points at (read-only).

Replaces tests/bdd/features/prometheus-stack-deployment.feature and crashloop-notification.feature. Prometheus and
Alertmanager are queried through the Kubernetes API-server service proxy, so no port-forward or credentials are needed. Run with `make test-live`.
Grafana login, datasource and dashboard checks need the admin password and are not ported.
"""

import json
import subprocess
from functools import cache

import lan_scope
import pytest

pytestmark = pytest.mark.smoke

NS = "monitoring"
PROM = f"/api/v1/namespaces/{NS}/services/prometheus-prometheus:9090/proxy"
ALERTMANAGER = f"/api/v1/namespaces/{NS}/services/prometheus-alertmanager:9093/proxy"


@cache
def raw(path: str) -> dict:
    return json.loads(subprocess.check_output(["kubectl", "get", "--raw", path], timeout=60))


@cache
def kubectl(*args: str) -> dict:
    return json.loads(subprocess.check_output(["kubectl", *args, "-o", "json"], timeout=60))


def query(promql: str) -> list[dict]:
    data = raw(f"{PROM}/api/v1/query?query={promql}")
    assert data["status"] == "success"
    return data["data"]["result"]


@cache
def targets() -> dict[str, list[str]]:
    """Scrape job -> health of each of its active targets."""
    jobs: dict[str, list[str]] = {}
    for t in raw(f"{PROM}/api/v1/targets?state=active")["data"]["activeTargets"]:
        jobs.setdefault(t["labels"]["job"], []).append(t["health"])
    return jobs


def test_namespace_is_active() -> None:
    assert kubectl("get", "ns", NS)["status"]["phase"] == "Active"


@pytest.mark.parametrize("app", ["prometheus-stack", "grafana-dashboards"])
def test_argocd_application_is_synced_and_healthy(app: str) -> None:
    status = kubectl("-n", "argocd", "get", "applications.argoproj.io", app)["status"]
    assert (status["sync"]["status"], status["health"]["status"]) == ("Synced", "Healthy")


@pytest.mark.parametrize(
    "prefix",
    [
        "prometheus-prometheus-prometheus-0",
        "alertmanager-prometheus-alertmanager-0",
        "prometheus-operator-",
        "prometheus-stack-grafana-",
        "prometheus-stack-kube-state-metrics-",
        "prometheus-stack-prometheus-node-exporter-",
    ],
)
def test_stack_pods_are_running_and_ready(prefix: str) -> None:
    pods = [p for p in kubectl("-n", NS, "get", "pods")["items"] if p["metadata"]["name"].startswith(prefix)]
    assert pods, f"no pod starting with {prefix}"
    for pod in pods:
        assert pod["status"]["phase"] == "Running"
        assert all(c["ready"] for c in pod["status"]["containerStatuses"]), pod["metadata"]["name"]


def test_prometheus_storage_is_a_bound_volume_of_at_least_20gi() -> None:
    pvcs = [
        p
        for p in kubectl("-n", NS, "get", "pvc")["items"]
        if p["metadata"]["name"].startswith("prometheus-prometheus-")
    ]
    assert pvcs and all(p["status"]["phase"] == "Bound" for p in pvcs)
    assert all(int(p["status"]["capacity"]["storage"].removesuffix("Gi")) >= 20 for p in pvcs)


def _ingresses_routing_to(service: str) -> list[dict]:
    return [
        i
        for i in kubectl("get", "ingress", "-A")["items"]
        if service in json.dumps(i["spec"].get("rules", []) + [i["spec"].get("defaultBackend", {})])
    ]


@pytest.mark.parametrize("service", ["prometheus-alertmanager", "alertmanager-operated"])
def test_alertmanager_is_not_exposed_by_any_ingress(service: str) -> None:
    """Alertmanager has no sign-in of its own, so it stays behind the API-server proxy."""
    assert [i["metadata"]["name"] for i in _ingresses_routing_to(service)] == []


def test_grafana_is_exposed_only_over_https() -> None:
    """Grafana is a front door (ADR-043, #2437): an ingress with GitHub sign-in, HTTPS only.

    Every host that reaches it must be covered by a TLS entry and redirected from HTTP; plain HTTP
    would send the sign-in over the network in clear text.
    """
    ingresses = _ingresses_routing_to("prometheus-stack-grafana")
    assert ingresses, "Grafana has no ingress: members cannot reach the DORA, metrics, logs and traces dashboards"
    for ing in ingresses:
        name = ing["metadata"]["name"]
        hosts = {r.get("host") for r in ing["spec"].get("rules", [])}
        tls_hosts = {h for t in ing["spec"].get("tls", []) for h in t.get("hosts", [])}
        assert hosts <= tls_hosts, f"ingress {name}: hosts without TLS: {sorted(h or '*' for h in hosts - tls_hosts)}"
        redirect = ing["metadata"].get("annotations", {}).get("nginx.ingress.kubernetes.io/ssl-redirect", "true")
        assert redirect == "true", f"ingress {name}: ssl-redirect is {redirect!r}, so HTTP is served"


def test_prometheus_api_answers_queries() -> None:
    assert query("up")


def test_alertmanager_config_has_routes_and_receivers() -> None:
    import yaml

    config = yaml.safe_load(raw(f"{ALERTMANAGER}/api/v2/status")["config"]["original"])
    assert config["route"]["receiver"]
    assert config["receivers"]
    assert raw(f"{ALERTMANAGER}/api/v2/status")["cluster"]["status"] in {
        "ready",
        "disabled",
    }  # disabled = single replica


@pytest.mark.parametrize(
    "job",
    [
        "prometheus-prometheus",
        "prometheus-alertmanager",
        "prometheus-operator",
        "kube-state-metrics",
        "node-exporter",
        "kubelet",
        "apiserver",
        "argocd-server-metrics",
        "fawkes/db-shared-dev",
        "monitoring/otel-collector-opentelemetry-collector-agent",
    ],
)
def test_required_scrape_jobs_are_up(job: str) -> None:
    assert job in targets(), f"Prometheus has no target for {job}"
    assert set(targets()[job]) == {"up"}


# Backstage's /metrics answers HTML where its Prometheus endpoint isn't enabled, so its target is down there (seen on
# k3s-lan; up on AKS since 22 Dec, #3485). Enable it on every cluster (or drop the ServiceMonitor), then remove this.
def is_backstage(job: str) -> bool:
    return job.rsplit("/", 1)[-1] == "backstage"


def test_every_scrape_target_is_up() -> None:
    down = {job for job, health in targets().items() if set(health) != {"up"}}
    if lan_scope.on_lan():  # a golden path's own target is down while its Rollout is (#2903)
        apps = {a["metadata"]["name"] for a in kubectl("-n", "argocd", "get", "applications.argoproj.io")["items"]}
        down = set(lan_scope.split(sorted(down), lan_scope.not_required_apps(sorted(down), apps)))
    if down and all(is_backstage(job) for job in down):
        pytest.xfail(f"only {sorted(down)} is down: Backstage's metrics endpoint is not enabled on this cluster")
    assert down == set()


def test_one_node_exporter_pod_per_node() -> None:
    nodes = len(kubectl("get", "nodes")["items"])
    ds = kubectl("-n", NS, "get", "ds", "prometheus-stack-prometheus-node-exporter")["status"]
    assert ds["desiredNumberScheduled"] == ds["numberReady"] == nodes
    assert len(targets()["node-exporter"]) == nodes


@pytest.mark.parametrize("metric", ["kube_pod_info", "kube_deployment_status_replicas", "kube_node_info"])
def test_kube_state_metrics_are_collected(metric: str) -> None:
    assert query(metric)


def test_crash_loop_alert_rule_is_loaded() -> None:
    rules = [
        r for i in kubectl("-n", NS, "get", "prometheusrules")["items"] for g in i["spec"]["groups"] for r in g["rules"]
    ]
    assert any(r.get("alert") == "KubePodCrashLooping" for r in rules)


def test_alertmanager_can_read_the_chat_webhook_file() -> None:
    def run(*args: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(["kubectl", "-n", NS, *args], check=False, capture_output=True, text=True, timeout=60)

    secret = run("get", "secret", "alertmanager-slack-webhook", "-o", "name")
    if "(Forbidden)" in secret.stderr:
        pytest.skip(
            "this account may not read Secret alertmanager-slack-webhook or exec into the pod: the AKS verifier is "
            "read-only, and exec is write access (#3485)"
        )
    if "(NotFound)" in secret.stderr:
        pytest.skip(
            "Secret alertmanager-slack-webhook not created; a person supplies it (platform/apps/prometheus/README.md)"
        )
    assert secret.returncode == 0, secret.stderr
    # test -s keeps the webhook URL itself out of the test output (#1808).
    exec_ = ["exec", "alertmanager-prometheus-alertmanager-0", "-c", "alertmanager", "--"]
    assert run(*exec_, "test", "-s", "/etc/alertmanager/secrets/slack-webhook-url").returncode == 0
