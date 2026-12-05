# Skill Router

Deterministic router that picks exactly ONE primary skill per user request, or returns NO_SKILL.

## Files

- `SKILL.md` — Router skill definition
- `routing.yaml` — All skills, trigger phrases, ambiguity rules
- `tests/routing_cases.yaml` — 15 test cases

## How to Add a Skill

1. Ensure the new skill has a `SKILL.md` with frontmatter `name` and `description`, and a "When to Use" section with 3–6 verbatim trigger phrases.
2. Add an entry to `routing.yaml` under `skills:` with:
   - `name` (must match SKILL.md frontmatter)
   - `handles`: 3–6 phrases quoted verbatim from the skill's "When to Use"
   - `subsumes`: list of child skill names this one absorbs (empty if leaf)
   - `cost_class`: light|medium|heavy
3. If the new skill overlaps with an existing one, add an entry to `ambiguities:` with `pair`, `rule`, and `prefer`.
4. Add a test case to `tests/routing_cases.yaml` (unambiguous or ambiguity).
5. Run verification: `yq eval . routing.yaml`

## How to Add an Ambiguity Rule

1. Identify the two skill names that could match the same request.
2. Write a one-sentence `rule` explaining why one wins (e.g., "parent subsumes child as broader scope").
3. Set `prefer` to the winning skill name.
3. Add a test case in `tests/routing_cases.yaml` showing the request and expected winner.

## How to Update Test Cases

1. Edit `tests/routing_cases.yaml`.
2. For ambiguity: add case with `expected_resolution` matching the rule text.
3. For unambiguous: add case with `expected_skill` and matched phrases.
4. For NO_SKILL: add case with `expected_skill: NO_SKILL` and empty `matched_phrases`.

## Verification

```bash
# Validate YAML syntax
yq eval . .agents/skills/skill-router/routing.yaml

# Verify router knows every routable skill
diff <(grep -oP '(?<=name: ).*' .agents/skills/skill-router/routing.yaml | grep -v unroutable | sort) \
     <(grep -hoP '(?<=^name: ).*' .agents/skills/*/SKILL.md .agents/skills/**/SKILL.md | grep -vE '^(dora-metrics|golden-path-template|kustomize-overlay-diff|promql-rule-audit|tekton-otel-instrument|tekton-pipeline-debug|slo-burn-rate-alert)$' | sort)
```

Expected: YAML parses; diff is empty (router knows all routable skills).
