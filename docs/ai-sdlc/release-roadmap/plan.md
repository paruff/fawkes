# Plan: release roadmap — milestones named for the value they deliver

**Traces to:** uFawkes.dev
[suite release plan](https://github.com/uFawkes/uFawkes.dev/blob/main/docs/ai-sdlc/suite-release/plan.md) |
**PRD:** [`../../prd/active.md`](../../prd/active.md) | **Delivery bar for 0.4 to 0.6:**
[`../client-scale-delivery/spec.md`](../client-scale-delivery/spec.md) and its
[`evidence.md`](../client-scale-delivery/evidence.md) | **Status:** Decided 2026-12-16 (#3174); milestones renamed to match GitHub 2026-12-22; order changed 2026-12-24 (R4, R7, R8).

**Current milestone:** [0.5 Self-serve delivery](https://github.com/uFawkes/fawkes/milestone/17). 0.4 shipped as
[`v0.4.0`](https://github.com/uFawkes/fawkes/releases/tag/v0.4.0) on 2026-12-23; its
evidence is in the [tracker](../client-scale-delivery/evidence.md). Issue status lives on
[the suite board](https://github.com/orgs/uFawkes/projects/1) (uFawkes org Project 1), not here.

Repo facts below were checked against `main` at `5173ac90` on 2026-12-16. No cluster was
reached while it was written.

## Why

On 2026-12-16 Fawkes was at `v0.3.167`, and Release Please only bumped the patch number. The
next step, until then called "Beta", was seven acceptance criteria (AC-BETA-01 to 07), none passed. A
release that lands only when all seven pass hides progress and goes against the small-batch
delivery Fawkes teaches. This plan replaces Alpha/Beta with milestones named for the value
each one delivers, each a minor release that ships when its criteria have evidence.

The owner also made a broader bet on adoption: Fawkes becomes the front door to the tools
a team already has, not only a stack that replaces them.

### What organizations look for when they adopt an IDP

This shapes what each milestone has to prove. Most published numbers come from vendor
surveys, so treat them as direction, not fact.

| Driver | What the organization wants | Where Fawkes answers it |
| --- | --- | --- |
| Automation and efficiency | Less toil and fewer tickets; ticket-driven ops is the frustration platforms exist to remove. Octopus's 2026 report found automation and efficiency, not developer experience, is why most platforms get funded | Golden paths (0.4), self-serve delivery (0.5) |
| Standards with guardrails | Security, compliance and cost rules applied once, by default. Adoption suffers when teams can bypass them | Signed images, sign-in, policy (0.4); install from releases (0.6) |
| Visibility | One place to see every service, its owner, its health and its delivery metrics. Measurement is still weak in most platforms | One front door (0.7), DORA (0.5, then other tools after 0.7), live status (0.8, on request) |
| Keep existing investments | Teams already run Git hosts, CI, planning and observability tools; replacing them blocks adoption, the most-cited platform challenge | The control-plane line (0.7 to 1.0) |
| AI readiness | Perforce's 2026 survey links mature platforms to AI success | Software factory |
| Avoid the "portal trap" | A portal without automation behind it looks good and changes little | The portal ships after delivery works (0.4 to 0.6 come first) |

Sources: [Octopus, Future of Platform Engineering](https://octopus.com/blog/future-of-platform-engineering),
[Perforce, State of Platform Engineering 2026](https://www.perforce.com/press-releases/state-of-platform-engineering-2026),
[VMware Weave, State of Platform Engineering Vol 4](https://www.vmware.com/docs/vmw-weave-state-of-platform-engineering-report-vol-4-2025),
[platformengineering.org, challenges in 2026](https://platformengineering.org/blog/the-biggest-challenges-platform-engineering-teams-are-facing-in-2026),
[Forrester via Computer Weekly](https://www.computerweekly.com/feature/Forrester-The-role-of-internal-developer-platforms-in-DevOps),
[The New Stack, 8 reasons to adopt](https://thenewstack.io/8-real-world-reasons-to-adopt-platform-engineering/?p=22749978).

## Decisions

| ID | Question | Answer |
| --- | --- | --- |
| R1 | Why the control plane? | A broader bet on how Fawkes gets adopted, not one team (owner, 2026-12-16) |
| R2 | Does the control plane change the 0.4 to 0.6 bar? | No (my call). The AC-BETA criteria stay as written; the control plane is the next line |
| R3 | How are releases named? | By the value they deliver, not Alpha/Beta (owner, 2026-12-16). The `AC-BETA-*` IDs stay, because a test and many issues cite them |
| R4 | Can a release wait on an adopter? | Yes for 0.6 and 0.8 (owner, 2026-12-24, replacing "No" of 2026-12-16). Neither starts until someone outside the project asks for it, because both serve teams Fawkes doesn't have yet. The other milestones don't wait: their criteria stay provable by a non-maintainer on a Fawkes-owned cluster |
| R5 | What does a version number mean? | A step in continuous development (owner, 2026-12-16). The owner ruled out tying 1.0 to Beta. This plan proposes 1.0 for the release that earns the open-source reading of 1.0: adoptable without replacing your tools, with a stability promise (my proposal, Q5) |
| R6 | Where does the full issue list live? | In GitHub milestones of the same names. This plan names only each milestone's goal issues |
| R7 | When do DORA numbers for services Fawkes doesn't deploy arrive? | Right after 0.7, ahead of 0.8 (owner, 2026-12-24). AC-CP-03 (#3179) moves out of 1.0 and ships as a minor release of its own. A team can use its numbers without moving any tool; live status is useful only once a team is there |
| R8 | Does the software factory wait for 1.0? | Its releases do. A trial doesn't (owner, 2026-12-24): ten small changes on the Python golden path, to staging only, beside 0.5. It isn't a release and blocks nothing: [software factory plan](../software-factory/plan.md) |

## Milestones

```text
0.4 Golden paths you can trust ─► 0.5 Self-serve delivery ─► 0.7 Heads-up display
  ─► DORA for your own tools (AC-CP-03) ─► 1.0 Come as you are
  ─► Scale  ·  Software factory          (Continuous improvement runs beside all of them)

Beside 0.5:          factory trial, ten changes to staging (R8)
Wait for a request:  0.6 Install from releases  ·  0.8 Live status (R4)
```

The names and numbers stay as they are, so links and issues still work; the order is what
changed on 2026-12-24. If nobody has asked for 0.6 or 0.8 when 1.0 is otherwise ready, the
owner decides whether 1.0 still needs them.

Each milestone ships when its criteria have evidence linked on their issues: a CI run, a
PipelineRun, an Argo CD sync, or a Grafana screenshot from a live query. A merged PR is not
evidence. Patch releases carry on in between. Issues stay under two days of agent work and
PRs under 400 lines.

| Milestone | Value | Closes | Goal issues |
| --- | --- | --- | --- |
| **0.4 Golden paths you can trust** | Python, Java and JavaScript services go from commit to staging on verified paths; Argo CD and Grafana use GitHub sign-in, and no UI shows platform data without a sign-in; no high or critical finding in an image Fawkes builds, and no critical one in any other running image, unless the owner has accepted it with a review date | AC-BETA-02, 04, 06 | #2992, #3052, #3054, #3058 |
| **0.5 Self-serve delivery** | A developer who isn't a maintainer signs in to Backstage with GitHub, scaffolds a service and ships to production through a reviewed promotion; DORA shows real per-service numbers | AC-BETA-01, 05 | #2354, #2629, #3463, #3034, #3053, #3057, #2355 |
| **0.6 Install from releases** (waits for a request, R4) | An empty Azure subscription becomes a working Fawkes from tagged releases, through CI-gated apply only; docs match what was built | AC-BETA-03, 07 | #2353, #2636 |
| **0.7 Heads-up display** | Every service has one Backstage page linking its repo, pipeline, board, image, dashboards and on-call, in whatever tools the team uses | AC-CP-01 | new 0.7 goal; config system #3076 |
| **0.8 Live status** (waits for a request, R4) | That page shows live status from non-Fawkes tools (GitLab, Jira, Jenkins, Datadog, PagerDuty first) | AC-CP-02 | new 0.8 goal; #2976 |
| **DORA for your own tools** (after 0.7, R7) | DORA metrics for services built and deployed by tools Fawkes doesn't run | AC-CP-03 | #3179 |
| **1.0 Come as you are** | The list of supported tools and how deep each goes, plus the 1.0 stability promise | AC-CP-04, AC-1.0-01 | new 1.0 goals |
| **1.x More tools and clouds** | Tool suite 2 and the cloud providers' own planes (Azure, then AWS, then GCP) in the heads-up display, each suite its own minor release | Spec to write | new suite goals |
| **Scale** | Separate production cluster, SLOs, load proven, serverless on Kubernetes, EKS | Spec to write | #2356, #1806 |
| **Software factory** | Prompt to production, with agents doing the work behind gates | Spec to write | new spec goal; #3129 |
| **Continuous improvement** | The way Fawkes is built keeps getting measurably better | Standing | #2748, new agents/commands goal, new review goal |

Each milestone has its own epic, which closes on that milestone's criteria: 0.4 is #3228
(AC-BETA-02, 04, 06), 0.5 is #3229 (AC-BETA-01, 05) and 0.6 is `#1805` (AC-BETA-03, 07).
Until 2026-12-17 `#1805` covered all three.

### Control-plane criteria (draft)

The control plane adopts a team's tools in three depths, each useful without the next.

- **AC-CP-01 (0.7).** A non-maintainer registers a repo Fawkes didn't create in under 10
  minutes, following a doc in `docs/`. Its page links to at least five of the tool
  categories below. Nothing is installed in the team's tools.
- **AC-CP-02 (0.8).** For one non-Fawkes tool in each of source, planning, CI and
  observability, the service page shows live status from the tool's API. Read-only tokens
  come from OpenBao through External Secrets. No UI is reachable without sign-in (#2437).
- **AC-CP-03 (after 0.7, before 0.8).** A service built and deployed by a non-Fawkes CI/CD tool shows
  deployment frequency, lead time and change failure rate on the DORA dashboard, from
  CDEvents or OpenTelemetry events fed into the existing recording rules (ADR-038).
- **AC-CP-04 (1.0).** An adopter doc lists every supported tool, its depth (link, status,
  DORA) and the standard it uses; a test fails when the doc and the shipped config disagree.
- **AC-1.0-01 (1.0).** The stability promise: an upgrade from the previous minor release
  runs in CI against what adopters pin (Terraform modules, Helm charts, Argo CD root app),
  and a deprecation policy is published. Within 1.x those artifacts don't break.

| Category | Standard or common API | Commonly used tools |
| --- | --- | --- |
| Source control | Git, SCM REST APIs, webhooks | GitHub, GitLab, Bitbucket, Azure Repos |
| Container registry | OCI Distribution API | GHCR, Harbor, Docker Hub, ECR, ACR, Artifactory |
| Planning | REST APIs | Jira, GitHub Issues/Projects, Linear, Azure Boards |
| CI | CDEvents, vendor REST APIs | GitHub Actions, GitLab CI, Jenkins, Azure Pipelines, CircleCI, Tekton |
| CD | CDEvents, vendor REST APIs | Argo CD, Flux, Spinnaker, Octopus |
| Observability | OpenTelemetry, PromQL | Prometheus/Grafana, Datadog, New Relic, Dynatrace, Splunk |
| Incidents and on-call | Vendor REST APIs, webhooks | PagerDuty, Opsgenie, incident.io, Grafana OnCall |
| Code quality and security | SARIF, vendor REST APIs | SonarQube, Snyk, Trivy, Dependabot |

Whether a maintained Backstage plugin exists for each tool is **not verified**; the 0.7 goal
checks before anything is promised. Spec decision C11 (GitHub only) holds through 0.6 and is
relaxed one category at a time from 0.7. The deployment configuration file (#3076 to #3081)
is how an adopter names their tools.

## Golden-path catalog

Fawkes has Python, Java and Node.js service paths, plus `slo` and `tekton-otel` add-ons.
Demand is an estimate from general industry knowledge, not research done for this plan.
Each path follows the same pattern: a reference repo `uFawkes/<name>-fawkes-path` and its
`-gitops` repo pass `golden-path-verification`, and the Backstage template scaffolds what the
reference repo runs. A path ships in whichever milestone it's ready for.

| Golden path | Demand | Builds on | Milestone | Issue |
| --- | --- | --- | --- | --- |
| Backend API service (Python, Java, Node.js) | High | Exists | 0.4 | #2992 |
| Web frontend (static or SSR, cached) | High | Node.js path | 0.7 (beside it) | #3127 |
| Serverless function | High | Knative or KEDA (Scale) | Scale | #3128 |
| Prompt to production | High (assumed) | Software factory | Software factory | #3129 |
| AI agent or LLM app | High | `observability` skill, uFawkesAI | Software factory | #1156 (telemetry) |
| Scheduled job or batch | Medium | Any language path | Unscheduled | none yet |
| Event-driven worker | Medium | KEDA (Scale) | Scale | none yet |
| Docs site | Medium | Backstage TechDocs | Unscheduled | none yet |
| Data pipeline, ML serving, library, infrastructure module | Medium | Batch, serverless, CI, `infra/` | Unscheduled | none yet |

## Continuous improvement

Fawkes's own process is part of the product: it has to show the loop it teaches. This
milestone is standing, not released, and it follows the layered review model in
[How the Claude Code team does code review](https://claude.dev/blog/solving-code-review-at-anthropic/):
every layer catches some problems, and every miss is fixed at its source.

| Layer | Today | Next | Issue |
| --- | --- | --- | --- |
| **Skills** | 37 skill families in `.agents/skills/` with a linter; 156 skills still carry schema warnings on the allowlist. The linter needs Python 3.10+ and fails on the system 3.9 | Graduate the rest; strict mode; routing baseline; rework per skill | #2748, #2741, #3059 to #3062 |
| **Agents** | `planner`, `builder`, `verifier`, `operator` in `.agents/agents/`, with name, description and `mode` only. Not exposed to Claude Code (no `.claude/agents/`) | Frontmatter that sets boundaries: allowed tools, paths each may write, what it must hand off, model tier | new agents/commands goal |
| **Commands** | Nine tool commands (`argocd-diff`, `helm-template`, …). None guide the process | Commands for each step: intent, spec, plan, build, verify, review, ship | new agents/commands goal |
| **Review** | [`REVIEW.md`](../../../REVIEW.md) points at the suite rules and lists checks | Failure modes per area, risk tiers set by the change, skip paths, nit cap, round cap, every finding answered | new review goal |
| **Learning loop** | Session learning log in the PRD; `[improvement]` issues | Every revert or incident becomes a review eval case; repeated review comments move into a skill, lint rule, `AGENTS.md` or `REVIEW.md` | new review goal; #2977 to #2980, #3172 |

## Open questions for the owner

| ID | Question | My default |
| --- | --- | --- |
| Q1 | Retitle #1805 from "Tracer Bullet Beta" to the 0.4 to 0.6 milestone names? | Yes |
| Q2 | Which tools does 0.8 support first? | GitLab, Jira, Jenkins, Datadog, PagerDuty; each needs a free tier or trial Fawkes can test against |
| Q3 | After 1.0, Scale or Software factory first? | Software factory, the differentiator; Scale items move up when Fawkes's own verification needs them |
| Q4 | Close #2304 (path to Beta phase 6)? Java evidence was accepted on #2352 and the footprint measurement moved off the path | Yes, as superseded by this plan |
| Q5 | Is 1.0 "Come as you are"? | Yes |

## What this plan doesn't do

- It doesn't change the AC-BETA criteria or their evidence rules.
- It lists goal issues, not tasks. Every open issue is assigned to a GitHub milestone.
- It doesn't edit the uFawkes.dev suite plan, which ends at Phase 6 (fawkes Alpha) and should link this plan.
