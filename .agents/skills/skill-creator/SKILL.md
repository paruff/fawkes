---
name: skill-creator
description: "Guided workflow for adding a new skill to the library with schema validation and overlap detection."
license: MIT
compatibility: opencode
when_to_use:
  - "adding a new skill to the library"
  - "creating a reusable prompt/agent for a recurring task"
when_not_to_use:
  - "editing an existing skill"
  - "writing a one-off prompt that will not be reused"
inputs:
  skill_name:
    type: string
    description: "Kebab-case name matching directory (e.g. 'my-new-skill')"
  description:
    type: string
    description: "One sentence ≤160 chars, no period at end"
  when_to_use_phrases:
    type: array
    items:
      type: string
    description: "≥1 trigger phrases from user intent"
  when_not_to_use_phrases:
    type: array
    items:
      type: string
    description: "≥1 exclusion phrases"
  inputs_schema:
    type: object
    additionalProperties:
      type: object
      properties:
        type:
          type: string
        description:
          type: string
    description: "Typed input schema (not free text)"
  outputs_schema:
    type: object
    additionalProperties:
      type: object
      properties:
        type:
          type: string
        description:
          type: string
    description: "Typed output schema"
  escalation:
    type: string
    description: "Behavior on invalid/ambiguous input (e.g. 'refuse and ask user to clarify')"
outputs:
  generated_skill_path:
    type: string
    description: "Path to generated SKILL.md"
  lint_result:
    type: object
    description: "PASS/WARN/FAIL from local lint check"
escalation: "If overlap > 60% with existing skill, refuse and ask user to extend existing skill or file router ambiguity rule."
---

# Skill: Skill Creator

> **Load trigger:** `"load skill-creator skill"` > **Token cost:** Low

## Purpose

Guide the user through creating a new skill that passes schema validation on first try.

## Process

1. **Ask for skill name** — Prompt: "What is the kebab-case name? (e.g. 'my-new-skill'). This becomes the directory name."
2. **Ask for description** — Prompt: "One sentence, ≤160 chars, no trailing period. What does this skill do?"
3. **Ask for when_to_use** — Prompt: "List ≥1 trigger phrases users would say to invoke this skill (e.g. 'when auditing Helm charts')."
4. **Ask for when_not_to_use** — Prompt: "List ≥1 exclusion phrases (e.g. 'when editing existing charts, not creating new ones')."
5. **Ask for inputs schema** — Prompt: "Define typed input fields as JSON object (not free text). Each field needs type and description."
6. **Ask for outputs schema** — Prompt: "Define typed output fields as JSON object."
7. **Ask for escalation** — Prompt: "What should the skill do on invalid/ambiguous input? (e.g. 'refuse and ask user to clarify')"
8. **Check overlap** — Compute Jaccard similarity between new `when_to_use` phrases and all existing skills' `when_to_use`. If any overlap > 60%, **refuse** and say: "Overlaps >60% with <skill-name>. Extend that skill or file a router ambiguity rule instead."
9. **Generate SKILL.md** — Render `.agents/skills/_template/SKILL.template.md` with collected answers.
10. **Run lint locally** — Execute `python .agents/skills/_lint/check.py`. If FAIL, show errors and offer to fix. If PASS, commit the new skill.

## Escalation

If the new skill's `when_to_use` phrases overlap an existing skill's by > 60%, refuse and ask the user to either extend the existing skill or file a router ambiguity rule.
