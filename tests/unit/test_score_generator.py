"""Property tests for charts/score-transformer/generator.py (SCORE -> Kubernetes manifests)."""

import importlib.util
from pathlib import Path

import yaml
from hypothesis import given
from hypothesis import strategies as st

_path = Path(__file__).resolve().parents[2] / "charts" / "score-transformer" / "generator.py"
_spec = importlib.util.spec_from_file_location("score_generator", _path)
assert _spec is not None and _spec.loader is not None, f"cannot load {_path}"
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)
ScoreGenerator = _mod.ScoreGenerator

label = st.from_regex(r"[a-z][a-z0-9]{0,20}", fullmatch=True)
envs = st.sampled_from(["dev", "staging", "prod"])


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
    """A workload never lands in the 'default' namespace, with or without a team."""
    ns = _gen(name, env, team).get_namespace()
    assert ns != "default"
    assert ns.endswith(f"-{env}")


@given(name=label, env=envs, team=st.one_of(st.none(), label), replicas=st.one_of(st.none(), st.integers(1, 50)))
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
