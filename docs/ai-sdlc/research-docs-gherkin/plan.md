# Plan: journey-mapping, user-personas and usability-testing stay Gherkin, checking the documents' structure

KL-19, paruff/fawkes#2713. The three old features (13, 12 and 15 scenarios; 1786 lines of steps) mostly searched the
research documents for keywords, and several steps checked cluster state (OpenReplay) or nothing. The documents are
repository files, so they become config-only features in `tests/unit/acceptance/` (run by the unit job), sharing a small
reader (`research_docs.py`: headings and resolved relative links).

- Journey mapping (AT-E3-005): each of the five maps has its persona, stages, key insights, validated research and
  improvement roadmap; the summary links to all five and has prioritised opportunities and success metrics; the README
  links to the template.
- User personas: each of the three personas covers role, goals, pain points, tools, behaviours, needs and journey
  touchpoints; the validation document validates each persona and has an update schedule; the README links to each
  persona and the template.
- Usability testing: the guide links to the script, observation checklist, analysis template and screener; each template
  has its working sections; the guide asks for explicit consent to participate and record and points to the consent form.

Known gap, `@known-gap-2880` (one scenario per feature): 23 relative links in these documents point at files that do
not exist.

Not ported: keyword checks for prose; the Backstage persona catalog entries and OpenReplay deployment (no catalog
entities exist; OpenReplay is deferred); `scripts/validate-at-e3-005.sh` and its Make target, which stay as they are.

## Verification Strategy

- `18 passed, 3 xfailed`; `--runxfail` fails the three link gaps on their own assertions.
- Red: renaming a journey's roadmap heading, breaking the summary's links to journey 05, renaming a persona section, a
  validation section and an analysis template section, breaking the guide's screener link and rewording the consent
  line each failed its scenario. All restored.
