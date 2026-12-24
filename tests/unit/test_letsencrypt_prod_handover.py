"""letsencrypt-prod moves out of the git-synced apps to each cluster's setup (#2629 question 2, option 1).

Step 1 (#3647) put Argo CD's Prune=false on both git copies, so removing them here leaves the live issuer in place.
Step 2 removes them: scripts/create-cluster-issuer.sh makes the issuer on each cluster instead.
"""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
NETWORKING = ROOT / "platform" / "networking" / "tls-cluster-issuer.yaml"


def _cluster_issuers(path: Path) -> set[str]:
    return {
        d["metadata"]["name"] for d in yaml.safe_load_all(path.read_text()) if d and d.get("kind") == "ClusterIssuer"
    }


def test_no_git_synced_manifest_defines_letsencrypt_prod() -> None:
    for path in (ROOT / "platform").rglob("*.yaml"):
        if "apps-deferred" in path.parts:
            continue
        text = path.read_text(errors="ignore")
        if "kind: ClusterIssuer" not in text:
            continue
        assert "letsencrypt-prod" not in _cluster_issuers(path), path


def test_other_issuers_are_unchanged() -> None:
    assert {"letsencrypt-staging", "selfsigned-issuer"} <= _cluster_issuers(NETWORKING)


def test_each_cluster_setup_makes_it() -> None:
    assert (ROOT / "scripts" / "create-cluster-issuer.sh").is_file()
