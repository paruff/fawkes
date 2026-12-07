"""Skills stay short: templates live in validated files and are linked, not inlined (#2745)."""

import json
import re
from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]
SKILLS = ROOT / ".agents" / "skills"
# Skills that moved content out: they link to templates/ or a sibling sub-skills.md.
# Discovered, not listed, so each split PR carries this identical file.
EXPECTED = [
    "tekton-otel-instrument",
    "golden-path-template",
    "slo-burn-rate-alert",
    "golden-path-validation",
    "pipeline-spec-enforcement",
    "skill-dependency-graph",
    "template-drift-detection",
]
EXTERNALISED = re.compile(r"\]\([^)]*(?:templates/|sub-skills\.md)")
LISTED = sorted(
    str(p.parent.relative_to(SKILLS)) for p in SKILLS.glob("**/SKILL.md") if EXTERNALISED.search(p.read_text())
)
LINK = re.compile(r"\]\((?!https?:|#)([^)#\[\]*?$\s]+)\)")


@pytest.mark.parametrize("name", LISTED)
def test_skill_under_150_lines(name):
    assert len((SKILLS / name / "SKILL.md").read_text().splitlines()) < 150


@pytest.mark.parametrize("name", LISTED)
def test_skill_links_resolve(name):
    skill = SKILLS / name / "SKILL.md"
    for target in LINK.findall(skill.read_text()):
        assert (skill.parent / target).resolve().exists(), f"{name}: broken link {target}"


@pytest.mark.parametrize(
    "path", sorted(p for d in ("tekton-otel", "slo") for p in (ROOT / "templates" / d).glob("*.yaml"))
)
def test_template_yaml_parses(path):
    docs = list(yaml.safe_load_all(path.read_text()))
    assert docs and all(d for d in docs)


def test_slo_rules_have_alert_and_expr():
    rules = yaml.safe_load((ROOT / "templates/slo/burn-rate-rules.yaml").read_text())["groups"][0]["rules"]
    assert len(rules) == 3 and all("alert" in r and "expr" in r and "for" in r for r in rules)


def test_collector_config_is_a_configmap_with_valid_collector_yaml():
    cm = yaml.safe_load((ROOT / "templates/tekton-otel/collector-config.yaml").read_text())
    assert cm["kind"] == "ConfigMap"
    assert "tail_sampling" in yaml.safe_load(cm["data"]["collector.yaml"])["processors"]


@pytest.mark.parametrize("path", sorted((SKILLS / "platform-engineering").glob("*/examples/*.json")))
def test_example_json_parses(path):
    json.loads(path.read_text())


def test_all_seven_skills_are_discovered():
    # Guard: a skill that drops its link must not silently leave the checks above.
    assert {Path(n).name for n in LISTED} >= {Path(n).name for n in EXPECTED}
