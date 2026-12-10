"""space-metrics and the survey service that calls it read one generated token from OpenBao."""

from pathlib import Path

import pytest
import yaml

ROOT = Path(__file__).resolve().parents[2]


def test_the_token_is_generated() -> None:
    script = (ROOT / "scripts/store-secrets.sh").read_text()
    assert "store fawkes space-metrics-secrets space_metrics_secrets" in script


@pytest.mark.parametrize("app", ["apps/space-metrics", "apps-deferred/devex-survey-automation"])
def test_the_pod_waits_for_the_token(app: str) -> None:
    # An optional reference would start the pod without a token whenever the Secret is late.
    docs = yaml.safe_load_all((ROOT / "platform" / app / "deployment.yaml").read_text())
    (deployment,) = [d for d in docs if d and d["kind"] == "Deployment"]
    env = {e["name"]: e for e in deployment["spec"]["template"]["spec"]["containers"][0]["env"]}
    ref = env["SPACE_METRICS_TOKEN"]["valueFrom"]["secretKeyRef"]
    assert ref == {"name": "space-metrics-secrets", "key": "api-token"}
