"""The signature policy ships alone, in Enforce, through its own Application (#3058, AC-BETA-06).

The folder and Application keep their `-audit` names: renaming them means editing Argo CD Application manifests,
which needs the owner. The mode is what the policy says, not what the folder is called.

platform/policies/ holds Enforce rules for the whole cluster; deploying it would switch those on as a side effect.
"""

from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
APP = ROOT / "platform/apps/kyverno/kyverno-policies-audit-application.yaml"
FOLDER = ROOT / "platform/policies-audit"
APPSET = ROOT / "platform/bootstrap/path-based-applications.yaml"


def _docs(path: Path) -> list[dict]:
    return [d for d in yaml.safe_load_all(path.read_text()) if d]


def test_the_application_points_at_the_audit_folder_only() -> None:
    (app,) = _docs(APP)
    assert app["metadata"]["name"] == "kyverno-policies-audit"
    assert app["spec"]["source"]["path"] == "platform/policies-audit"
    assert app["spec"]["destination"]["namespace"] == "kyverno"


def test_the_signature_policy_folder_holds_only_the_enforce_signature_policy() -> None:
    kust = _docs(FOLDER / "kustomization.yaml")[0]
    assert kust["resources"] == ["verify-golden-path-images.yaml"]
    for policy in _docs(FOLDER / "verify-golden-path-images.yaml"):
        assert policy["spec"]["validationFailureAction"] == "Enforce"
        assert all(v["failureAction"] == "Enforce" for r in policy["spec"]["rules"] for v in r["verifyImages"])


def test_the_signature_policy_is_not_also_in_the_enforce_folder() -> None:
    kust = _docs(ROOT / "platform/policies/kustomization.yaml")[0]
    assert "verify-golden-path-images.yaml" not in kust["resources"]


def test_the_path_based_applicationset_generates_it() -> None:
    text = APPSET.read_text()
    assert "platform/apps/kyverno/kyverno-policies-audit-application.yaml" in text


def test_tag_pinned_golden_path_images_are_not_failed_for_having_no_digest() -> None:
    """The golden-path Deployments reference version tags (python-fawkes-path:4b153b5). verifyDigest with no mutateDigest
    fails every one of them, so the policy report could never be clean (seen on fawkes-dev-aks, 2026-12-20)."""
    (policy,) = _docs(FOLDER / "verify-golden-path-images.yaml")
    for rule in policy["spec"]["rules"]:
        for verify in rule["verifyImages"]:
            assert not (verify.get("verifyDigest", True) and not verify.get("mutateDigest", False)), rule["name"]
