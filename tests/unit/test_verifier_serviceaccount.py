"""The golden-path verifier account is in Git, and the runbook that creates it names its cluster on every command (#3416).

Owner decision, 2026-12-26 (#3416 question 1, option 1): create the verifier account on k3s-lan and apply the same
verifier RBAC files there. On AKS the account was made by hand, with no manifest. On 24 Dec a script ran against the
wrong cluster because it used the current context, so every kubectl command in the runbook passes --context.
"""

import re
from pathlib import Path

import yaml

RUNBOOK_DIR = Path(__file__).resolve().parents[2] / "docs/runbooks/golden-path-verifier"
MANIFEST = RUNBOOK_DIR / "serviceaccount.yaml"
RUNBOOK = RUNBOOK_DIR / "README.md"
RBAC_FILES = ["read-rbac.yaml", "portforward-rbac.yaml", "admission-probe-rbac.yaml", "dex-test-users-rbac.yaml"]
CLUSTERS = {"k3s-lan", "fawkes-dev-aks"}


def docs(path: Path) -> list[dict]:
    return [d for d in yaml.safe_load_all(path.read_text()) if d]


def test_one_service_account_and_its_token_secret_nothing_else() -> None:
    assert sorted(d["kind"] for d in docs(MANIFEST)) == ["Secret", "ServiceAccount"]


def test_the_account_is_fawkes_golden_path_verifier_and_mounts_no_token_in_pods() -> None:
    (sa,) = [d for d in docs(MANIFEST) if d["kind"] == "ServiceAccount"]
    assert sa["metadata"] == {"name": "golden-path-verifier", "namespace": "fawkes"}
    assert sa["automountServiceAccountToken"] is False


def test_the_token_secret_is_filled_by_the_cluster_never_by_git() -> None:
    (secret,) = [d for d in docs(MANIFEST) if d["kind"] == "Secret"]
    assert secret["type"] == "kubernetes.io/service-account-token"
    assert secret["metadata"]["namespace"] == "fawkes"
    assert secret["metadata"]["annotations"] == {"kubernetes.io/service-account.name": "golden-path-verifier"}
    assert "data" not in secret and "stringData" not in secret


def test_every_verifier_rbac_file_binds_this_account() -> None:
    (sa,) = [d for d in docs(MANIFEST) if d["kind"] == "ServiceAccount"]
    subject = {"kind": "ServiceAccount", **sa["metadata"]}
    for name in RBAC_FILES:
        bindings = [d for d in docs(RUNBOOK_DIR / name) if d["kind"] in ("RoleBinding", "ClusterRoleBinding")]
        assert bindings, name
        assert all(b["subjects"] == [subject] for b in bindings), name


def commands() -> list[str]:
    """Shell lines of the runbook's code blocks, with continuation lines joined."""
    blocks = re.findall(r"```bash\n(.*?)```", RUNBOOK.read_text(), flags=re.DOTALL)
    return [line.strip() for block in blocks for line in block.replace("\\\n", " ").splitlines() if line.strip()]


def test_every_kubectl_command_names_its_cluster() -> None:
    calls = [m for line in commands() for m in re.findall(r"kubectl\b[^|;)]*", line)]
    assert calls
    for call in calls:
        context = re.search(r"--context[ =](\S+)", call)
        assert context and context.group(1) in CLUSTERS, call
        if '--kubeconfig "$OUT"' not in call:  # only the new single-context file may get a current context
            assert "use-context" not in call and "current-context" not in call, call


def test_the_runbook_applies_the_account_and_the_same_rbac_files_on_k3s_lan() -> None:
    applied = {m for line in commands() for m in re.findall(r"kubectl --context k3s-lan apply -f (\S+)", line)}
    assert applied == {f"docs/runbooks/golden-path-verifier/{n}" for n in ["serviceaccount.yaml", *RBAC_FILES]}


def test_the_runbook_never_prints_the_token() -> None:
    for line in commands():
        if ".data.token" in line:
            assert line.startswith('TOKEN="$(') or line.endswith("| wc -c"), line
        assert not re.search(r"\b(echo|printf|cat)\b.*\$TOKEN", line), line


def test_the_secret_is_set_on_the_repo_under_its_current_name() -> None:
    text = RUNBOOK.read_text()
    assert "--repo uFawkes/fawkes" in text
    assert "paruff/fawkes" not in text
