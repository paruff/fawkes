"""ReviewEngine against a fake GitHub, RAG service and LLM (httpx.MockTransport); replaces ai-code-review.feature."""

import json
from pathlib import Path
from typing import TYPE_CHECKING

import httpx
import pytest
from prompts.loader import PromptLoader

if TYPE_CHECKING:
    from app.main import ReviewComment
    from app.reviewer import ReviewEngine

# app.main reads its settings from the environment at import; importing it here, at collection, would freeze them
# before test_main.py's fixtures set them. So the app is imported inside each test.

ROOT = Path(__file__).resolve().parents[2]
LLM_ANSWER = '```json\n[{"line": 3, "comment": "Use a parameterised query.", "severity": "high", "confidence": 0.9},'
LLM_ANSWER += ' {"line": 7, "comment": "Maybe rename?", "severity": "low", "confidence": 0.4}]\n```'


class FakeApis:
    """Records every request and answers like GitHub, the RAG service and an OpenAI-style LLM."""

    def __init__(self, files: list[dict], llm_status: int = 200, rag_status: int = 200) -> None:
        self.files, self.llm_status, self.rag_status = files, llm_status, rag_status
        self.requests: list[httpx.Request] = []

    def __call__(self, request: httpx.Request) -> httpx.Response:
        self.requests.append(request)
        url = str(request.url)
        if url.endswith(".diff"):
            return httpx.Response(200, text="diff --git a/x b/x")
        if url.endswith("/files"):
            return httpx.Response(200, json=self.files)
        if url.startswith("http://rag"):
            results = [{"content": f"standard {i}"} for i in range(5)]
            return httpx.Response(self.rag_status, json={"results": results})
        if url.startswith("http://llm"):
            return httpx.Response(self.llm_status, json={"choices": [{"message": {"content": LLM_ANSWER}}]})
        if url.endswith("/reviews"):
            return httpx.Response(200, json={})
        return httpx.Response(404)

    def sent(self, prefix: str) -> list[dict]:
        return [json.loads(r.content) for r in self.requests if str(r.url).startswith(prefix)]


def engine(apis: FakeApis) -> "ReviewEngine":
    from app.reviewer import ReviewEngine

    client = httpx.AsyncClient(transport=httpx.MockTransport(apis))
    return ReviewEngine("http://rag", "key", "http://llm/v1/chat", "model", "token", "http://sonar", "", client)


def comment(confidence: float, category: str = "security") -> "ReviewComment":
    from app.main import ReviewComment

    return ReviewComment(path="a.py", line=1, body="b", category=category, severity="high", confidence=confidence)


async def test_rag_context_is_queried_for_the_changed_file_types_and_capped_at_three_results() -> None:
    apis = FakeApis([])
    context = await engine(apis)._query_rag_for_context([{"filename": "auth/login.py"}, {"filename": "README"}])
    assert apis.sent("http://rag")[0]["query"].endswith("for py files")
    assert context == "standard 0\n\nstandard 1\n\nstandard 2"


async def test_rag_outage_degrades_to_no_context() -> None:
    assert await engine(FakeApis([], rag_status=503))._query_rag_for_context([{"filename": "a.py"}]) == ""


async def test_llm_sees_the_rag_context_and_a_truncated_patch() -> None:
    apis = FakeApis([])
    from app.reviewer import MAX_PATCH_SIZE

    found = await engine(apis)._analyze_file_with_llm("a.py", "x" * 5000, "security", "use bcrypt", PromptLoader())
    system, user = (m["content"] for m in apis.sent("http://llm")[0]["messages"])
    assert "use bcrypt" in system
    assert "x" * MAX_PATCH_SIZE in user and "x" * (MAX_PATCH_SIZE + 1) not in user
    assert [(c.line, c.severity, c.category) for c in found] == [(3, "high", "security"), (7, "low", "security")]


async def test_llm_error_yields_no_comments_rather_than_a_crash() -> None:
    assert (
        await engine(FakeApis([], llm_status=500))._analyze_file_with_llm("a.py", "+x", "security", "", PromptLoader())
        == []
    )


def test_unparseable_llm_output_yields_no_comments() -> None:
    assert engine(FakeApis([]))._parse_llm_response("not json", "a.py", "security") == []


def test_low_confidence_comments_are_filtered_and_drive_the_false_positive_estimate() -> None:
    e = engine(FakeApis([]))
    kept = e._filter_comments([comment(0.9), comment(0.59), comment(0.7)])
    assert [c.confidence for c in kept] == [0.9, 0.7]
    assert e._estimate_false_positive_rate(kept) == pytest.approx(0.2)
    assert e._estimate_false_positive_rate([]) == 0.0


async def test_review_posts_at_most_the_comment_limit_each_with_category_and_severity() -> None:
    from app.reviewer import MAX_COMMENTS_PER_REVIEW

    apis = FakeApis([])
    await engine(apis)._post_review_to_github("o/r", 7, [comment(0.8)] * (MAX_COMMENTS_PER_REVIEW + 5))
    (review,) = apis.sent("https://api.github.com/repos/o/r/pulls/7/reviews")
    assert review["event"] == "COMMENT"
    assert len(review["comments"]) == MAX_COMMENTS_PER_REVIEW
    assert review["comments"][0]["body"].startswith("**[SECURITY]** [HIGH]")


def test_readme_documents_the_required_configuration() -> None:
    readme = (ROOT / "README.md").read_text()
    for var in ("GITHUB_TOKEN", "GITHUB_WEBHOOK_SECRET", "LLM_API_KEY", "SONARQUBE_URL", "RAG_SERVICE_URL"):
        assert var in readme


async def test_a_pull_request_review_posts_its_high_confidence_findings() -> None:
    apis = FakeApis([{"filename": "a.py", "patch": "+query(f'...{x}')", "status": "modified"}])
    pr = {"number": 7, "diff_url": "https://github.com/o/r/pull/7.diff"}
    result = await engine(apis).review_pull_request(pr, {"full_name": "o/r"})
    assert result.total_issues == 1  # one LLM call per file, one finding above the 0.6 bar
    assert len(apis.sent("https://api.github.com/repos/o/r/pulls/7/reviews")[0]["comments"]) == 1


async def test_large_pull_requests_review_only_the_first_files() -> None:
    from app.reviewer import MAX_FILES_TO_REVIEW

    files = [{"filename": f"f{i}.py", "patch": "+x", "status": "modified"} for i in range(50)]
    apis = FakeApis(files)
    await engine(apis)._generate_review_comments("", files, "", [])
    reviewed = {m["messages"][1]["content"].split("file: ")[1].split("\n")[0] for m in apis.sent("http://llm")}
    assert reviewed == {f"f{i}.py" for i in range(MAX_FILES_TO_REVIEW)}


async def test_test_coverage_is_one_of_the_reviewed_categories() -> None:
    class TestCoverageAnswer(FakeApis):
        def __call__(self, request: httpx.Request) -> httpx.Response:
            if str(request.url).startswith("http://llm"):
                answer = '```json\n[{"line": 1, "category": "test_coverage", "comment": "Add a test.", "severity": "low", "confidence": 0.9}]\n```'
                return httpx.Response(200, json={"choices": [{"message": {"content": answer}}]})
            return super().__call__(request)

    apis = TestCoverageAnswer([{"filename": "a.py", "patch": "+def f(): ...", "status": "modified"}])
    result = await engine(apis).review_pull_request({"number": 7, "diff_url": "https://x/7.diff"}, {"full_name": "o/r"})
    assert "test_coverage" in {c.category for c in result.comments}


def test_a_sonarqube_finding_duplicating_an_ai_comment_is_dropped() -> None:
    ai = comment(0.9)
    ai.line, ai.body = 3, "SQL injection"
    sonar = {"file": "a.py", "line": 3, "message": "SQL injection", "category": "security", "severity": "HIGH"}
    assert len(engine(FakeApis([]))._merge_with_sonarqube([ai], [sonar])) == 1


async def test_failed_review_post_raises_so_the_caller_counts_an_error() -> None:
    class PostFails(FakeApis):
        def __call__(self, request: httpx.Request) -> httpx.Response:
            if str(request.url).endswith("/reviews"):
                return httpx.Response(500, text="boom")
            return super().__call__(request)

    apis = PostFails([])
    with pytest.raises(httpx.HTTPStatusError):
        await engine(apis)._post_review_to_github("o/r", 7, [comment(0.8)])


async def test_one_llm_call_per_file_not_one_per_category() -> None:
    files = [{"filename": f"{name}.py", "patch": "+x = 1"} for name in ("a", "b", "c")]
    apis = FakeApis(files)
    await engine(apis)._generate_review_comments("diff", files, "", [])
    assert len(apis.sent("http://llm")) == len(files)


def test_llm_controlled_labels_cannot_create_unbounded_metric_series() -> None:
    """Comment category and severity feed COMMENT_COUNT labels; clamp anything outside the known sets (review I1)."""
    answer = '```json\n[{"line": 1, "category": "prompt-injected", "comment": "x", "severity": "catastrophic", "confidence": 0.9}]\n```'
    (clamped,) = engine(FakeApis([]))._parse_llm_response(answer, "a.py", "all")
    assert (clamped.category, clamped.severity) == ("best_practices", "medium")

    valid = '```json\n[{"line": 1, "category": "security", "comment": "x", "severity": "HIGH", "confidence": 0.9}]\n```'
    (kept,) = engine(FakeApis([]))._parse_llm_response(valid, "a.py", "all")
    assert (kept.category, kept.severity) == ("security", "high")
