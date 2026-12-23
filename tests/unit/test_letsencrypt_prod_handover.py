"""letsencrypt-prod moves out of the git-synced apps to each cluster's setup (#2629 question 2, option 1).

Step 1 of 2: both git copies of the ClusterIssuer carry Argo CD's Prune=false, so that when step 2 removes them from
git, Argo CD leaves the live issuer in place for the cluster's setup to take over, and no certificate renewal on AKS
is left without an issuer.
"""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
COPIES = [
    ROOT / "platform" / "networking" / "tls-cluster-issuer.yaml",
    ROOT / "platform" / "apps" / "cert-manager" / "cluster-issuer-letsencrypt-prod.yaml",
]


def _prod_issuers(path: Path) -> list[dict]:
    return [
        d
        for d in yaml.safe_load_all(path.read_text())
        if d and d.get("kind") == "ClusterIssuer" and d["metadata"]["name"] == "letsencrypt-prod"
    ]


def test_every_git_copy_of_letsencrypt_prod_is_never_pruned() -> None:
    found = 0
    for path in COPIES:
        for issuer in _prod_issuers(path):
            found += 1
            options = issuer["metadata"].get("annotations", {}).get("argocd.argoproj.io/sync-options", "")
            assert "Prune=false" in options.split(","), path
    assert found == 2


def test_other_issuers_are_unchanged() -> None:
    names = {d["metadata"]["name"] for d in yaml.safe_load_all(COPIES[0].read_text()) if d}
    assert {"letsencrypt-staging", "selfsigned-issuer"} <= names
