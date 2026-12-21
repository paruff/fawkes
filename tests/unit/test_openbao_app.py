"""OpenBao replaces Vault and initializes itself (ADR-037, #2380)."""

import os
import re
import subprocess
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
APP = ROOT / "platform" / "apps" / "openbao" / "openbao-application.yaml"


def server_values() -> dict:
    app = yaml.safe_load(APP.read_text())
    return yaml.safe_load(app["spec"]["source"]["helm"]["values"])["server"]


def config() -> str:
    return server_values()["standalone"]["config"]


def test_openbao_is_part_of_every_cluster() -> None:
    appset = (ROOT / "platform" / "bootstrap" / "platform-applicationset.yaml").read_text()
    assert '"platform/apps/openbao/openbao-application.yaml"' in appset


def test_static_seal_reads_the_generated_key_from_a_file() -> None:
    seal = re.search(r'seal "static" \{(.*?)\}', config(), re.DOTALL)
    assert seal, "no static seal"
    assert re.search(r'current_key\s*=\s*"file:///openbao/unseal/key"', seal.group(1))
    mounts = {m["mountPath"]: m for m in server_values()["volumeMounts"]}
    assert mounts["/openbao/unseal"]["readOnly"] is True
    volumes = {v["name"]: v for v in server_values()["volumes"]}
    assert volumes[mounts["/openbao/unseal"]["name"]]["secret"]["secretName"] == "openbao-unseal-key"


def test_self_init_sets_up_kv_and_two_narrow_roles() -> None:
    cfg = config()
    for path in (
        "sys/mounts/secret",
        "sys/auth/kubernetes",
        "auth/kubernetes/config",
        "auth/kubernetes/role/external-secrets",
        "auth/kubernetes/role/secrets-writer",
    ):
        assert f'path = "{path}"' in cfg, path
    # External Secrets may only read; nothing is granted on sys/ or other mounts, except that
    # roles-admin may manage ACL policies (#2529, ADR-037).
    reader = re.search(r'"path \\"secret/data/\*\\" \{ capabilities = \[([^]]*)\]', cfg)
    assert reader and reader.group(1) == '\\"read\\"'
    sys_paths = re.findall(r'path \\"(sys/[^\\]*)\\"', cfg)
    assert all(p.startswith("sys/policies/acl/") for p in sys_paths), sys_paths
    assert sys_paths.count("sys/policies/acl/*") == 1


def test_bootstrap_generates_the_unseal_key_once() -> None:
    script = (ROOT / "scripts" / "bootstrap-secrets.sh").read_text()
    assert "ensure_secret openbao openbao-unseal-key" in script


def run_bootstrap(tmp_path: Path, key_exists: bool) -> str:
    """Run bootstrap-secrets.sh against a stub kubectl; return what it was asked to do."""
    log = tmp_path / "kubectl.log"
    stub = tmp_path / "kubectl"
    stub.write_text(
        "#!/usr/bin/env bash\n"
        f'echo "$*" >> "{log}"\n'
        f'if [[ "$*" == *"get secret"* ]]; then exit {0 if key_exists else 1}; fi\n'
    )
    stub.chmod(0o755)
    env = {**os.environ, "PATH": f"{tmp_path}:{os.environ['PATH']}"}
    subprocess.run(["bash", str(ROOT / "scripts" / "bootstrap-secrets.sh")], env=env, check=True)
    return log.read_text()


def test_bootstrap_creates_a_missing_unseal_key(tmp_path: Path) -> None:
    assert "-n openbao create secret generic openbao-unseal-key --from-file=key=" in run_bootstrap(tmp_path, False)


def test_bootstrap_never_replaces_the_unseal_key(tmp_path: Path) -> None:
    # Replacing it would make everything OpenBao stores unreadable.
    log = run_bootstrap(tmp_path, True)
    assert "openbao-unseal-key" in log
    assert "create secret generic openbao-unseal-key" not in log
