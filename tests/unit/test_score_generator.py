"""Property tests for charts/score-transformer/generator.py (SCORE -> Kubernetes manifests)."""

import importlib.util
import sys
from pathlib import Path

import pytest
import yaml
from hypothesis import example, given
from hypothesis import strategies as st

_path = Path(__file__).resolve().parents[2] / "charts" / "score-transformer" / "generator.py"
_spec = importlib.util.spec_from_file_location("score_generator", _path)
assert _spec is not None and _spec.loader is not None, f"cannot load {_path}"
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)
ScoreGenerator = _mod.ScoreGenerator

label = st.from_regex(r"[a-z][a-z0-9]{0,20}", fullmatch=True)
envs = st.sampled_from(["staging", "prod"])


def _gen(name, env, team=None, replicas=None):
    g = ScoreGenerator("unused.yaml", env, "unused")
    ext = {}
    if team:
        ext.setdefault("fawkes", {})["team"] = team
    if replicas is not None:
        ext.setdefault("fawkes", {})["deployment"] = {"replicas": replicas}
    g.score_data = {
        "apiVersion": "score.dev/v1b1",
        "metadata": {"name": name},
        "containers": {"main": {"image": "ghcr.io/example/app:1.2.3"}},
        "extensions": ext,
    }
    return g


@given(name=label, env=envs, team=st.one_of(st.none(), label))
def test_namespace_is_never_the_kubernetes_default(name, env, team):
    """A workload lands in its environment's golden-path namespace, never 'default', with or without a team."""
    ns = _gen(name, env, team).get_namespace()
    assert ns != "default"
    assert ns == env


@given(name=label, env=envs, team=st.one_of(st.none(), label), replicas=st.one_of(st.none(), st.integers(1, 50)))
@example(name="no", env="staging", team="yes", replicas=None)  # YAML 1.1 reads bare no/yes as booleans
def test_deployment_renders_valid_yaml_matching_the_spec(name, env, team, replicas):
    """The Deployment parses as YAML and carries the SCORE name, namespace and replica count (default 2)."""
    g = _gen(name, env, team, replicas)
    doc = yaml.safe_load(g.generate_deployment())
    assert doc["kind"] == "Deployment"
    assert doc["metadata"]["name"] == name
    assert doc["metadata"]["namespace"] == g.get_namespace()
    assert doc["spec"]["replicas"] == (2 if replicas is None else replicas)
    assert doc["metadata"]["labels"]["managed-by"] == "score"


@given(name=label, env=envs)
def test_ingress_host_has_no_unreplaced_environment_placeholder(name, env):
    """${ENVIRONMENT} in a route host is always substituted."""
    g = _gen(name, env)
    g.score_data["route"] = {"host": f"{name}.${{ENVIRONMENT}}.example.com"}
    doc = yaml.safe_load(g.generate_ingress())
    assert "${" not in yaml.safe_dump(doc)
    assert f"{name}.{env}.example.com" in yaml.safe_dump(doc)


FULL_SCORE = {
    "apiVersion": "score.dev/v1b1",
    "metadata": {"name": "shop"},
    "containers": {"main": {"image": "ghcr.io/example/shop:1.2.3"}},
    "service": {"ports": {"http": {"port": 80, "targetPort": 8080, "protocol": "tcp"}}},
    "route": {"host": "shop.${ENVIRONMENT}.example.com"},
    "resources": {
        "data": {"type": "volume", "properties": {"size": "5Gi"}},
        "db": {"type": "postgres"},
        "cache": {"type": "dns"},
    },
}


def _write_score(tmp_path, data):
    path = tmp_path / "score.yaml"
    path.write_text(yaml.safe_dump(data))
    return path


def test_generate_all_writes_one_manifest_per_declared_part(tmp_path):
    """A full spec yields a Deployment, Service, Ingress, a PVC per volume and an ExternalSecret per database."""
    g = ScoreGenerator(str(_write_score(tmp_path, FULL_SCORE)), "staging", str(tmp_path / "out"))
    g.load_score()
    g.generate_all()
    written = {p.name: yaml.safe_load(p.read_text()) for p in (tmp_path / "out").iterdir()}
    assert set(written) == {
        "deployment.yaml",
        "service.yaml",
        "ingress.yaml",
        "pvc-data.yaml",
        "externalsecret-db.yaml",
    }
    assert written["service.yaml"]["spec"]["ports"][0]["protocol"] == "TCP"
    assert written["pvc-data.yaml"]["spec"]["resources"]["requests"]["storage"] == "5Gi"
    assert written["externalsecret-db.yaml"]["kind"] == "ExternalSecret"


def test_generate_all_skips_parts_the_spec_does_not_declare(tmp_path):
    """A workload with only containers gets only a Deployment."""
    only_containers = {k: FULL_SCORE[k] for k in ("apiVersion", "metadata", "containers")}
    g = ScoreGenerator(str(_write_score(tmp_path, only_containers)), "prod", str(tmp_path / "out"))
    g.load_score()
    g.generate_all()
    assert [p.name for p in (tmp_path / "out").iterdir()] == ["deployment.yaml"]


def test_load_score_rejects_a_missing_file(tmp_path):
    """A wrong path fails with the path in the message."""
    g = ScoreGenerator(str(tmp_path / "nope.yaml"), "staging", str(tmp_path))
    with pytest.raises(FileNotFoundError, match="nope.yaml"):
        g.load_score()


@pytest.mark.parametrize("data", [{"metadata": {"name": "x"}}, {"apiVersion": "apps/v1"}])
def test_load_score_rejects_files_that_are_not_score_specs(tmp_path, data):
    """No apiVersion, or one that is not score.dev/*, is refused before anything is generated."""
    g = ScoreGenerator(str(_write_score(tmp_path, data)), "staging", str(tmp_path))
    with pytest.raises(ValueError, match="apiVersion"):
        g.load_score()


def test_cli_exit_codes(tmp_path, monkeypatch):
    """main() returns 0 for a valid spec and 1, with the error on stderr, for a bad one."""
    good = _write_score(tmp_path, FULL_SCORE)
    argv = ["generator.py", "--score", str(good), "--environment", "staging", "--output", str(tmp_path / "out")]
    monkeypatch.setattr(sys, "argv", argv)
    assert _mod.main() == 0

    monkeypatch.setattr(sys, "argv", [*argv[:2], str(tmp_path / "missing.yaml"), *argv[3:]])
    assert _mod.main() == 1
