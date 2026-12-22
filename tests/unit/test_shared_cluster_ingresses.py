"""No Ingress on a shared cluster without TLS and a reason to be public (#2437, #3052).

The rule (#2437): nothing is reachable from the internet unless it has HTTPS and a sign-in,
or, for a machine endpoint, its own authentication. This test reads every path-sourced
Application the bootstrap ApplicationSets deploy, collects the manifests Argo CD would
apply, and checks each Ingress against an allowlist. Helm-rendered UIs are covered by
their own tests (Grafana: test_monitoring_not_public.py; Argo CD: test_azure_argocd_root.py).
"""

import re
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
BOOTSTRAP = ROOT / "platform" / "bootstrap"
APPSETS = ("path-based-applications.yaml", "platform-applicationset.yaml")
PLAIN_APPS = ("networking-application.yaml",)

# host -> why it may be public. Adding a host needs the #2437 rule met and a reviewer.
ALLOWED_HOSTS = {
    "hooks.platform.ufawkes.dev": "Tekton webhook: GitHub IP allowlist and HMAC secret (#3055)",
}


def _application_files() -> list[Path]:
    files = [BOOTSTRAP / name for name in PLAIN_APPS]
    for name in APPSETS:
        files += [ROOT / p for p in re.findall(r'- path: "([^"]+-application\.yaml)"', (BOOTSTRAP / name).read_text())]
    return files


def _manifest_files(source: Path) -> list[Path]:
    kustomization = source / "kustomization.yaml"
    if not kustomization.exists():
        return sorted(source.glob("*.yaml"))
    found: list[Path] = []
    for entry in yaml.safe_load(kustomization.read_text()).get("resources", []) or []:
        target = source / entry
        found += _manifest_files(target) if target.is_dir() else [target]
    return found


def _ingresses() -> list[tuple[str, dict]]:
    out: list[tuple[str, dict]] = []
    for app_file in _application_files():
        spec = yaml.safe_load(app_file.read_text())["spec"]
        source = spec.get("source") or spec["sources"][0]
        if "github.com/uFawkes/fawkes" not in source.get("repoURL", "") or not source.get("path"):
            continue
        for manifest in _manifest_files(ROOT / source["path"]):
            for doc in yaml.safe_load_all(manifest.read_text()):
                if isinstance(doc, dict) and doc.get("kind") == "Ingress":
                    out.append((str(manifest.relative_to(ROOT)), doc))
    return out


def test_the_scan_finds_the_known_webhook_ingress() -> None:
    """Guards the scanner itself: if it finds nothing, the checks below prove nothing."""
    hosts = {r["host"] for _, ing in _ingresses() for r in ing["spec"]["rules"]}
    assert "hooks.platform.ufawkes.dev" in hosts


@pytest.mark.parametrize("where,ingress", _ingresses(), ids=lambda v: v if isinstance(v, str) else "")
def test_every_shared_cluster_ingress_has_tls_and_an_allowed_host(where: str, ingress: dict) -> None:
    hosts = [r["host"] for r in ingress["spec"]["rules"]]
    assert ingress["spec"].get("tls"), f"{where}: Ingress without TLS"
    unknown = [h for h in hosts if h not in ALLOWED_HOSTS]
    assert not unknown, f"{where}: public host(s) {unknown} are not on the #2437 allowlist"
