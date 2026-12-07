"""Score the skill router against the cases in skill-router/tests/routing_cases.yaml.

Asks a Claude model to act as the router (same data the router uses) and checks
its pick against each case's `expected_skill`. Calls the API, so it costs money
and needs credentials; it is run by hand, not in CI.

    pip install anthropic==2.17.0 pyyaml
    python .agents/skills/_eval/routing_eval.py --dry-run          # no API call
    python .agents/skills/_eval/routing_eval.py --min-accuracy 0.8
"""

import argparse
import importlib.util
import os
import sys
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path

import yaml

ROUTER = Path(".agents/skills/skill-router")
NO_SKILL = "NO_SKILL"
DEFAULT_MODEL = "claude-opus-5-5"


@dataclass(frozen=True)
class Result:
    case_id: str
    expected: str
    got: str | None
    passed: bool


def build_system_prompt(routing: dict) -> str:
    """Router instructions plus every skill's trigger phrases and ambiguity rules."""
    lines = [
        (
            "You are a skill router. Pick exactly ONE skill for the user's request, or "
            f"{NO_SKILL} if none fits. Reply with the skill name only, nothing else."
        ),
        "",
        "Skills (name: trigger phrases):",
    ]
    lines += [f"- {s['name']}: {'; '.join(s['handles'])}" for s in routing["skills"]]
    lines += ["", "When two skills could match, apply these rules:"]
    lines += [f"- {' vs '.join(a['pair'])}: prefer {a['prefer']} ({a['rule']})" for a in routing.get("ambiguities", [])]
    return "\n".join(lines)


def parse_choice(text: str, names: set[str]) -> str | None:
    """The first whitespace-separated token if it is a known skill or NO_SKILL."""
    tokens = text.strip().split()
    if tokens and (tokens[0] in names or tokens[0] == NO_SKILL):
        return tokens[0]
    return None


def run_eval(cases: list[dict], choose: Callable[[str], str | None]) -> list[Result]:
    results = []
    for c in cases:
        got = choose(c["request"])
        results.append(Result(c["id"], c["expected_skill"], got, got == c["expected_skill"]))
    return results


def make_chooser(model: str, system_prompt: str, names: set[str]) -> Callable[[str], str | None]:
    import anthropic  # lazy: only the live run needs the SDK and credentials

    client = anthropic.Anthropic()

    def choose(request: str) -> str | None:
        response = client.messages.create(
            model=model,
            max_tokens=4096,  # thinking tokens count against this
            system=system_prompt,
            cache_control={"type": "ephemeral"},
            output_config={"effort": "low"},
            messages=[{"role": "user", "content": request}],
        )
        if response.stop_reason != "end_turn":
            return None  # refusal or truncation is scored as a miss, not retried
        text = next((b.text for b in response.content if b.type == "text"), "")
        return parse_choice(text, names)

    return choose


def missing_prereq() -> str | None:
    """One-line fix for a missing SDK or API key, else None."""
    if importlib.util.find_spec("anthropic") is None:
        return "The anthropic package is missing: pip install anthropic==2.17.0 pyyaml"
    if not os.environ.get("ANTHROPIC_API_KEY"):
        return "ANTHROPIC_API_KEY is not set: export ANTHROPIC_API_KEY=<your key> (or use --dry-run)"
    return None


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    p.add_argument("--model", default=DEFAULT_MODEL)
    p.add_argument("--min-accuracy", type=float, default=0.8)
    p.add_argument("--dry-run", action="store_true", help="print prompt size and case count only")
    args = p.parse_args(argv)

    routing = yaml.safe_load((ROUTER / "routing.yaml").read_text())
    cases = yaml.safe_load((ROUTER / "tests" / "routing_cases.yaml").read_text())["test_cases"]
    names = {s["name"] for s in routing["skills"]}
    system_prompt = build_system_prompt(routing)

    if args.dry_run:
        print(f"{len(cases)} cases, {len(names)} skills, system prompt {len(system_prompt)} chars")
        return 0

    if problem := missing_prereq():
        print(problem, file=sys.stderr)
        return 2

    try:
        results = run_eval(cases, make_chooser(args.model, system_prompt, names))
    except Exception as e:
        if not type(e).__module__.startswith("anthropic"):
            raise
        print(f"API call failed: {e}", file=sys.stderr)  # e.g. billing, bad key, bad request
        return 2
    for r in results:
        if not r.passed:
            print(f"MISS {r.case_id}: expected {r.expected}, got {r.got}")
    accuracy = sum(r.passed for r in results) / len(results)
    print(f"{args.model}: {accuracy:.0%} ({sum(r.passed for r in results)}/{len(results)})")
    return 0 if accuracy >= args.min_accuracy else 1


if __name__ == "__main__":
    sys.exit(main())
