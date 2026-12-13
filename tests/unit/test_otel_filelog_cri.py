"""The collector's filelog receiver must parse containerd (CRI) log lines, not Docker JSON (#2770)."""

import re
from pathlib import Path

import yaml

REPO_ROOT = Path(__file__).resolve().parents[2]
APPLICATIONS = [
    REPO_ROOT / "platform/apps/opentelemetry/otel-collector-application.yaml",
    REPO_ROOT / "platform/lab/otel-collector-application.yaml",
]
CRI_LINE = '2026-12-06T20:44:50.147123456Z stdout F {"level":"info","traceId":"0af7651916cd43dd8448eb211c80319c"}'


def operators(path: Path) -> list[dict]:
    doc = yaml.safe_load(path.read_text())
    values = yaml.safe_load(doc["spec"]["source"]["helm"]["values"])
    return values["config"]["receivers"]["filelog"]["operators"]


def existing() -> list[Path]:
    return [p for p in APPLICATIONS if p.exists()]


def test_filelog_has_no_docker_json_wrapper_parsing() -> None:
    for path in existing():
        ids = [op.get("id") or op["type"] for op in operators(path)]
        assert "json_parser" not in ids, f"{path}: Docker JSON wrapper parser still present"
        assert not any(op["type"] == "move" and op.get("from") == "attributes.log" for op in operators(path)) or (
            "cri_parser" in ids and ids.index("cri_parser") < ids.index("move")
        ), f"{path}: attributes.log is moved before a CRI parser creates it"


def test_cri_parser_splits_a_containerd_line() -> None:
    for path in existing():
        cri = next(op for op in operators(path) if op.get("id") == "cri_parser")
        assert cri["parse_from"] == "body"
        # the chart escapes a literal $ as $$
        match = re.match(cri["regex"].replace("$$", "$"), CRI_LINE)
        assert match, f"{path}: CRI regex does not match a containerd line"
        assert match["stream"] == "stdout"
        assert match["log"].startswith('{"level":"info"')


def test_container_parser_handles_hyphenated_container_names() -> None:
    """Container names such as repo-server and grafana-sc-dashboard contain hyphens."""
    path = "/var/log/containers/grafana-5454999dcf-rf5sh_monitoring_grafana-sc-dashboard-" + "a" * 64 + ".log"
    for app in existing():
        parser = next(op for op in operators(app) if op.get("id") == "container_parser")
        match = re.match(parser["regex"].replace("$$", "$"), path)
        assert match, f"{app}: container_parser does not match a hyphenated container name"
        assert match["container_name"] == "grafana-sc-dashboard"
        assert match["pod_name"] == "grafana-5454999dcf-rf5sh"
        assert match["namespace"] == "monitoring"
