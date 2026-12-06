# Skill Evals

`routing_eval.py` measures whether a model, given the router's data, picks the
expected skill for each case in `skill-router/tests/routing_cases.yaml`. It
complements `_lint/check_router.py`, which only checks the data is consistent.

```bash
pip install anthropic==2.17.0 pyyaml     # needs ANTHROPIC_API_KEY or `ant auth login`
python .agents/skills/_eval/routing_eval.py --dry-run                 # no API call
python .agents/skills/_eval/routing_eval.py --model claude-opus-5-5   # live run
```

- One request per case; the system prompt (all skills and ambiguity rules) is cached.
- Refusals and truncated replies count as misses; they are not retried on a fallback model.
- Exit 1 if accuracy is below `--min-accuracy` (default 0.8, a placeholder until a baseline run exists).
- Not run in CI: it costs money and needs a secret. Run it by hand after changing `routing.yaml`.
