# Plan: release roadmap — Beta in small releases, then a control plane, then a software factory

**Traces to:** uFawkes.dev
[suite release plan](https://github.com/paruff/uFawkes.dev/blob/main/docs/ai-sdlc/suite-release/plan.md)
(Phase 7, fawkes Beta) | **Beta bar:** [`../client-scale-delivery/spec.md`](../client-scale-delivery/spec.md)
| **Evidence:** [`../client-scale-delivery/evidence.md`](../client-scale-delivery/evidence.md)
| **Status:** Draft, 2026-12-16. Not approved. No issues have been created from it.

Repo facts below were checked against `main` at `5173ac90` on 2026-12-16. No cluster was
reached while it was written.

## Why

Fawkes is at `v0.3.167`, and Release Please only bumps the patch number. Beta is one
large step: seven acceptance criteria (AC-BETA-01 to 07), none passed yet. A release that
lands only when all seven pass hides progress and goes against the small-batch delivery
Fawkes teaches. This plan breaks Beta into minor releases, each of which closes criteria
that are verified.

The owner also made a broader bet on adoption (2026-12-16): Fawkes should be the front
door to the tools a team already has, not only a stack the team replaces its tools with.
Teams adopt Fawkes through a control plane, Backstage, that points developers at their
existing source control, registries, planning, CI, CD and observability tools through
standard APIs. A software factory comes after that.

## Decisions so far

| ID | Question | Answer |
| --- | --- | --- |
| R1 | Why the control plane? | A broader bet on how Fawkes gets adopted, not one particular team (owner, 2026-12-16) |
| R2 | Does the control plane change the Beta bar? | No (my call). Beta stays the spec in `client-scale-delivery/`. The control plane is the next release line, so Beta's evidence work isn't reopened |
| R3 | How is Beta split? | Into minor releases that each close a set of AC-BETA criteria (my call, below) |
| R4 | What version is Beta? | The minor release in which AC-BETA-07 passes. In this draft that's `0.6.0` (my call, open as Q1) |
| R6 | Does `1.0.0` mean anything special? | No (owner, 2026-12-16). A version number is a step in continuous development, not a GA milestone. Releases go up by one minor version when their criteria pass, and the major version only changes for a breaking change to what adopters pin |
| R5 | Can a release wait on an adopter? | No (owner, 2026-12-16). No release waits on adopter engagement. Every criterion must be provable by a non-maintainer on a Fawkes-owned cluster, and Fawkes picks the tools it integrates first |

## Release line

```text
0.4 Secure golden paths ─► 0.5 Self-serve, measured ─► 0.6 Install from releases = Beta
        ─► 0.7 Front door: link ─► 0.8 Front door: status ─► 0.9 DORA from any pipeline
        ─► Scale (spec Goal 2) and Software factory, ordered later (Q3)
```

Each minor release ships only when its acceptance criteria have evidence linked on their
issues (a CI run, a PipelineRun, an Argo CD sync, or a Grafana screenshot from a live
query), the same rule `evidence.md` enforces. Patch releases carry on as they do today in
between. Every issue stays under two days of agent work, and every PR stays under 400 lines.

### 0.4 — Secure golden paths

The work closest to done. It makes the three language paths real and every UI safe to open.

| Closes | Waiting on today |
| --- | --- |
| AC-BETA-02 Golden paths | JavaScript reference repo (#2992). Python and Java accepted on #2352 |
| AC-BETA-04 Single sign-on | GitHub sign-in proven on AKS (#2190, #3052), prod approver role (#3034), Backstage Ingress and patched image (#2629, #2375) |
| AC-BETA-06 No known P0 security issues | #3054 re-measured. Kyverno `verifyImages` (#3058) |

### 0.5 — Self-serve and measured

A developer who isn't a maintainer ships a service on their own, and the DORA dashboard
shows it truthfully.

| Closes | Waiting on today |
| --- | --- |
| AC-BETA-01 Self-serve delivery | A non-maintainer's own run (#2354), on the Fawkes cluster, which the spec already accepts when there's no adopter (R5). Staging and prod namespaces (#3053). Nightly `golden-path-verification` green against staging. Canary rollback proven once (#1805) |
| AC-BETA-05 Real DORA metrics | Per-service dashboard view. Empty known-gaps list in the drift test (#2310, #2314). Screenshots (#3033). Canary deploys subtracted from `dora:*` rules (#3057) |

### 0.6 — Install from releases (Beta)

An adopter goes from an empty Azure subscription to AC-BETA-01 using tagged Fawkes
releases only. Then the docs describe what was built.

| Closes | Waiting on today |
| --- | --- |
| AC-BETA-03 Infrastructure from versioned releases | Run in Fawkes's own `fawkes-verify-rg`, not an adopter's subscription (R5). Tagged Terraform modules, Helm charts and Argo CD root app. Empty-subscription runbook (#2353). `RELEASE_PLEASE_TOKEN` (#3051) |
| AC-BETA-07 Claims match reality | The other six. Last by design |

Closing 0.6 closes #1805.

### 0.7 to 0.9 — The control plane (the adoption bet)

Backstage becomes the front door to the team's existing tools. Adoption happens in three
depths, and each one is a release on its own, because each one is useful without the next.

| Depth | What the developer gets | How it works |
| --- | --- | --- |
| **0.7 Link** | One page per service with links to its repo, pipeline, board, image, dashboards and on-call | Catalog descriptors and annotations only. No API calls, no credentials. Works with any tool that has a URL |
| **0.8 Status** | That page also shows live status: last build, open issues, deploy state, alerts | Backstage plugins that read each tool's public API with a read-only token stored in OpenBao |
| **0.9 DORA from any pipeline** | DORA metrics for services built and deployed by tools other than Tekton and Argo CD | External CI/CD sends standard events, CDEvents or OpenTelemetry, to the collector. The existing recording rules (ADR-038) compute DORA from them |

0.9 makes Fawkes's DORA showcase work for tools Fawkes doesn't run. That's what keeps
"bring your own tools" from becoming "lose your metrics".

#### Proposed acceptance criteria (draft)

- **AC-CP-01 (0.7).** A repo that Fawkes didn't create is registered in Backstage in
  under 10 minutes by a non-maintainer, following a doc in `docs/`. Its page links to at
  least five of the categories below. No Fawkes component is installed in their tools.
- **AC-CP-02 (0.8).** For one tool in each of source, planning, CI and observability
  that isn't part of the Fawkes stack, the service page shows live status from that tool's
  API. Tokens come from OpenBao through External Secrets. No UI is reachable without
  sign-in (the #2437 rule still applies).
- **AC-CP-03 (0.9).** A service built and deployed by a non-Fawkes CI/CD tool shows
  deployment frequency and lead time on the DORA dashboard from real events. Its
  change-failure rate comes from incidents in a non-Fawkes incident tool.
- **AC-CP-04 (0.9).** An adopter-facing doc lists every supported tool, its depth (link,
  status, DORA) and the standard it uses, and a test fails if the doc and the shipped
  plugin config disagree.

#### Tools by category (which ones is open, Q2)

The bet is on standard APIs first and popular tools second. The tools below are commonly
used. That a Backstage plugin exists for each, and is maintained, is **not verified**: the
0.7 spec checks every one before anything is promised.

| Category | Standard or common API | Commonly used tools |
| --- | --- | --- |
| Source control | Git, SCM REST APIs, webhooks | GitHub, GitLab, Bitbucket, Azure Repos |
| Container registry | OCI Distribution API | GHCR, Harbor, Docker Hub, ECR, ACR, Artifactory |
| Planning | REST APIs (no shared standard) | Jira, GitHub Issues/Projects, Linear, Azure Boards |
| CI | CDEvents, vendor REST APIs | GitHub Actions, GitLab CI, Jenkins, Azure Pipelines, CircleCI, Tekton |
| CD | CDEvents, vendor REST APIs | Argo CD, Flux, Spinnaker, Octopus |
| Observability | OpenTelemetry, PromQL | Prometheus/Grafana, Datadog, New Relic, Dynatrace, Splunk |
| Incidents and on-call | Vendor REST APIs, webhooks | PagerDuty, Opsgenie, incident.io, Grafana OnCall |
| Code quality and security | SARIF, vendor REST APIs | SonarQube, Snyk, Trivy, Dependabot |

Spec decision C11 (GitHub only) still holds for Beta. The control-plane releases are
where it gets relaxed, one category at a time.

### After 0.9 — Scale and Software factory

**Scale** is Goal 2 in the Beta spec, unchanged: a separate production cluster, SLOs and
alerting, load proven at a target rate, serverless on Kubernetes (Knative, KEDA), Valkey,
AKS to EKS, and incident practice.

**Software factory** (outline only, spec written later). Fawkes already practices the
loop in its own repo: intent → spec → plan in `docs/ai-sdlc/`, issues routed to agents by
label, agent PRs behind CI gates and human review, and DORA on the result. The software
factory packages that loop for adopters, so a team gets it the way it gets a golden path.
Its first deliverable is the prompt-to-product golden path below.

Whether Scale or Software factory comes first is open (Q3).

## Golden-path catalog

What Fawkes has today: Python, Java and Node.js service templates (`templates/`), plus
`slo` and `tekton-otel` add-ons. This table lists the paths teams ask for most, from
general industry knowledge, not from research done for this plan. Demand is my estimate.

| Golden path | What a team gets | Demand | Builds on | Proposed release |
| --- | --- | --- | --- | --- |
| Backend API service (Python, Java, Node.js) | Service, pipeline, deploy, DORA | High | Exists | 0.4 (gates Beta) |
| Web frontend (SPA or server-rendered) | Static or SSR app, preview environment per PR, CDN or ingress, web vitals | High | Node.js path | First after Beta (Q4) |
| Scheduled job or batch | CronJob, retries, run history, alert on failure | Medium | Any language path | Control-plane line, small |
| Event-driven worker | Queue or stream consumer that scales on lag | Medium | KEDA (Scale) | Scale |
| Serverless function | Scale-to-zero HTTP function | High | Knative (Scale, spec C3) | Scale |
| Prompt-to-product | Idea → intent → spec → plan → issues → agent PRs → deployed service, with gates | High (assumed) | Software factory | Software factory, first deliverable |
| AI agent or LLM app | Model access, evals in CI, `gen_ai` tracing, cost dashboard | High | Observability skill, uFawkesAI | Software factory |
| Data pipeline | Scheduled ETL with data-quality checks | Medium | Batch path | Later |
| ML model serving | Model packaging, canary, drift metrics | Medium | Serverless or API path | Later |
| Docs site | TechDocs or static site published from the repo | Medium | Backstage TechDocs | Control-plane line, small |
| Library or package | Versioned package published to a registry, no deploy | Medium | CI only | Later |
| Infrastructure module | Terraform module with plan in CI and tagged releases | Medium | `infra/` conventions, AC-BETA-03 | Later |

Each new path follows the Beta pattern: a reference repo `paruff/<name>-fawkes-path`
and its `-gitops` repo pass `golden-path-verification`, and the Backstage template
scaffolds what the reference repo runs.

## Open questions for the owner

| ID | Question | My default |
| --- | --- | --- |
| Q1 | Is Beta `0.6.0`, with "Beta" only in the release notes? | Yes. No version is held back for a label (R6) |
| Q2 | Which tools does 0.8 support first, one per category? | Fawkes picks them (R5), by standard API first and popularity second: GitLab, Jira, Jenkins, Datadog, PagerDuty. Each needs a free tier or trial Fawkes can test against |
| Q3 | After 0.9, Scale first or Software factory first? | Software factory, because it's the differentiator. Scale items move up when Fawkes's own verification needs them |
| Q4 | Does the frontend golden path wait for the control plane, or run beside 0.7? | Beside 0.7. It reuses the Node.js path and has no dependency on the control plane |

## What this plan doesn't do

- It doesn't change the Beta bar, the AC-BETA criteria or their issues.
- It creates no issues and moves nothing on Project #7. Once approved, each release gets
  one `goal` issue, and its plan links issues rather than listing tasks.
- The suite release plan in uFawkes.dev isn't edited here. If approved, Phase 7 there
  should link this plan.
