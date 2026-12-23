"""Tekton runs the golden path and its webhook rejects forged pushes, on the cluster kubectl points at.

Replaces tests/bdd/features/golden-path-tekton.feature (deleted in a follow-up PR). Read-only except that the webhook test posts two pushes with
bad or missing signatures; they are rejected and, being for a non-main ref, could not start a run anyway.
Run with `make test-live`. The Pipeline's task order, scan gate and promotion chain are unit tests on the YAML.
"""

import json
import re
import subprocess
import time
import urllib.request
from functools import cache
from pathlib import Path

import lan_scope
import pytest
import yaml

pytestmark = pytest.mark.smoke

NS = "fawkes"
PIPELINE = "python-fawkes-path-pipeline"
LISTENER = "github-push-listener"
REPO_PIPELINE = Path(__file__).resolve().parents[2] / "platform/apps/tekton/golden-path-pipeline.yaml"


@cache
def kubectl(*args: str) -> dict:
    return json.loads(subprocess.check_output(["kubectl", "-n", NS, *args, "-o", "json"], timeout=60))


@pytest.mark.parametrize(
    "name", ["tekton-pipelines-controller", "tekton-triggers-controller", "tekton-triggers-core-interceptors"]
)
def test_controller_is_fully_available(name: str) -> None:
    status = kubectl("get", "deploy", name)["status"]
    assert status.get("availableReplicas", 0) == status["replicas"] > 0


def test_cluster_pipeline_matches_the_repo() -> None:
    repo = next(d for d in yaml.safe_load_all(REPO_PIPELINE.read_text()) if d and d["kind"] == "Pipeline")
    live = kubectl("get", "pipeline", PIPELINE)
    assert [t["name"] for t in live["spec"]["tasks"]] == [t["name"] for t in repo["spec"]["tasks"]]


def test_latest_build_and_push_succeeded() -> None:
    runs = kubectl("get", "taskrun", "-l", f"tekton.dev/pipeline={PIPELINE},tekton.dev/pipelineTask=build-and-push")
    finished = [r for r in runs["items"] if r.get("status", {}).get("completionTime")]
    required = lan_scope.required_apps()
    if not finished and required is not None and "python-fawkes-path" not in required:
        pytest.skip("no golden path build here: the golden paths aren't required on k3s-lan yet (#2903)")
    assert finished, "no finished build-and-push TaskRun"
    latest = max(finished, key=lambda r: r["status"]["completionTime"])
    assert latest["status"]["conditions"][0]["reason"] == "Succeeded", latest["metadata"]["name"]


def test_event_listener_pod_is_running_and_ready() -> None:
    pods = kubectl("get", "pod", "-l", f"eventlistener={LISTENER}")["items"]
    assert pods
    assert all(p["status"]["phase"] == "Running" for p in pods)
    assert all(c["ready"] for p in pods for c in p["status"]["containerStatuses"])


def test_webhook_rejects_bad_and_missing_signatures() -> None:
    since = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(time.time() - 5))
    body = json.dumps({"ref": "refs/heads/signature-test", "repository": {"full_name": "paruff/python-fawkes-path"}})
    forward = subprocess.Popen(
        ["kubectl", "-n", NS, "port-forward", f"svc/el-{LISTENER}", ":8080"], stdout=subprocess.PIPE, text=True
    )
    try:
        assert forward.stdout
        port = re.search(r"127\.0\.0\.1:(\d+)", forward.stdout.readline())
        assert port, "port-forward did not start"
        for signature in ({"X-Hub-Signature-256": "sha256=" + "0" * 64}, {}):
            headers = {"X-GitHub-Event": "push", "Content-Type": "application/json", **signature}
            request = urllib.request.Request(f"http://127.0.0.1:{port[1]}/", body.encode(), headers)
            urllib.request.urlopen(request, timeout=30).close()  # 202 either way; the interceptor log is the evidence
    finally:
        forward.terminate()
        forward.wait(timeout=10)
    wanted = ("payload signature check failed", "no X-Hub-Signature-256 header set")
    logs = ""
    for _ in range(15):
        logs = subprocess.check_output(
            ["kubectl", "-n", NS, "logs", "deploy/tekton-triggers-core-interceptors", f"--since-time={since}"],
            text=True,
            timeout=60,
        )
        if all(w in logs for w in wanted):
            return
        time.sleep(2)
    pytest.fail(f"interceptor did not log both rejections {wanted}")
