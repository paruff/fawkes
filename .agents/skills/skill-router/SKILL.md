---
name: skill-router
description: "Pick one primary skill, or NO_SKILL, when several .agents skills could apply to a request, using routing.yaml's phrases and ambiguity rules"
license: MIT
compatibility: opencode
---

# Skill: Skill Router

> **Load trigger:** `"load skill-router skill"` > **Token cost:** Low

## Purpose

Route every user request to exactly ONE primary skill from `.agents/skills/` based on verbatim trigger phrases from each skill's "when to use" section. Resolve all known ambiguity pairs deterministically. Return NO_SKILL for out-of-domain or nonsense requests.

## When to Use

- Before any agent task begins, to select the correct skill
- When multiple skills could apply, to pick the single best match
- When no skill clearly matches, to return NO_SKILL with near-misses

## When NOT to Use

- Do not use to execute the skill's work — only to select it
- Do not override an explicit user skill choice (e.g., "use skill X")

## Inputs

- `request`: User's natural language request (string)
- `routing.yaml`: Configuration mapping skills to trigger phrases and ambiguity rules

## Outputs

- `selected_skill`: Name of the single chosen skill, or "NO_SKILL"
- `confidence`: high|medium|low
- `matched_phrases`: List of trigger phrases that matched
- `ambiguity_resolved`: Name of ambiguity rule applied (if any)
- `near_misses`: Up to 2 skills with partial keyword overlap (when NO_SKILL)

## Process

1. **Parse request**: Extract keywords from user request (lowercase, split on non-alphanumeric).
2. **Match**: Compare the request with each routable skill's `handles` phrases in routing.yaml and keep the skills it plainly matches.
3. **Resolve ambiguities**: Where two remain, apply the `ambiguities` rule for that pair; without one, prefer the parent named in `subsumes`.
4. **Return result**: If exactly one skill remains after resolution, return it with confidence. If zero skills, return NO_SKILL with top 2 near-misses (skills it partly matches). If >1 skill remains and no ambiguity rule applies, return NO_SKILL with ambiguity flag.

## Escalation

- If routing.yaml is invalid YAML or missing required fields, halt and report "ROUTER_CONFIG_ERROR".
- If a user explicitly names a skill ("use skill X"), bypass router and load that skill directly.
- If request is empty or only whitespace, return NO_SKILL.
