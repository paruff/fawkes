# Questions for Phil: issue 2992 (JavaScript golden path reaches staging on AKS)

Lisa's agent session stopped before starting issue 2992. Two reasons:

- Lisa set a limit of 3 items per session. Issue 2718 used all three: draft PRs 3231, 3232 and 3233.
- What is left of 2992 hits the stop rules she gave: it needs a live cluster, owner decisions, or
  more than 5 files.

Read from `main` at `729102d` (2026-12-17) and the issue comments up to 2026-12-17 14:22 UTC.
Please answer under each question.

## 1. Which part of 2992 should Lisa take?

The open exit criteria are the devex plane (2 checks pending), the evidence links, and the test that
the reference repo matches `templates/nodejs-service/`. Most of the remaining work is on the cluster
or in GitHub settings. Which piece is meant for Lisa?

Answer:

## 2. The template-matches-reference test

Python and Java each have `tests/unit/test_<language>_template_matches_reference.py` with a fixture
copy under `tests/fixtures/`. There is no Node.js one on `main`. Adding it means about 10 files
(the Java fixture has 11), which is over the 5-file limit in `AGENTS.md` section 6. Do you approve a
PR of that size? It also needs read access to `paruff/nodejs-fawkes-path`.

Answer:

## 3. Buildpacks and the Node.js Dockerfile

`docs/ai-sdlc/kaniko-to-buildpacks/plan.md` step 3 switches the Node.js build to buildpacks and
step 5 removes the skeleton `Dockerfile`. Should a new Node.js fixture leave the `Dockerfile` out,
or wait until step 3 merges?

Answer:

## 4. The 2 pending devex checks

Your comment of 2026-12-17 14:22 UTC gives three options for "TechDocs Viewable": A, widen the
catalog scope; B, wait for sign-in (issue 2190); C, check the docs build instead. "Pipeline Status
Viewable" has no Backstage plugin. Which option do you want, and what should the pipeline check do?

Answer:

## 5. Access for agent sessions

Lisa's cloud agent sessions reach GitHub through the REST API only, one attached repository at a
time. Project boards (Projects v2, GraphQL) are not reachable from there, so board access may only
help Lisa directly (unverified until tried). Grafana and Argo CD in the uFawkes org would need their
own read-only connection. How do you want agents to read Grafana and Argo CD, if at all? No
credential will go in Git.

Answer:
