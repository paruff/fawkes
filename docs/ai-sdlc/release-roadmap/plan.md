# Plan: release roadmap — milestones named for the value they deliver

**Traces to:** uFawkes.dev
[suite release plan](https://github.com/paruff/uFawkes.dev/blob/main/docs/ai-sdlc/suite-release/plan.md)
(Phase 7) | **PRD:** [`../../prd/active.md`](../../prd/active.md) | **Delivery bar for 0.4 to 0.6:**
[`../client-scale-delivery/spec.md`](../client-scale-delivery/spec.md) and its
[`evidence.md`](../client-scale-delivery/evidence.md) | **Status:** Draft, 2026-12-16, for owner review.

Repo facts below were checked against `main` at `5173ac90` on 2026-12-16. No cluster was
reached while it was written.

## Why

Fawkes is at `v0.3.167`, and Release Please only bumps the patch number. The next step,
until now called "Beta", is seven acceptance criteria (AC-BETA-01 to 07), none passed yet. A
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
| Visibility | One place to see every service, its owner, its health and its delivery metrics. Measurement is still weak in most platforms | Heads-up display (0.7), live status (0.8), DORA (0.5, 1.0) |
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
| R4 | Can a release wait on an adopter? | No (owner, 2026-12-16). Every criterion is provable by a non-maintainer on a Fawkes-owned cluster, and Fawkes picks the tools it integrates first |
| R5 | What does a version number mean? | A step in continuous development (owner, 2026-12-16). The owner ruled out tying 1.0 to Beta. 1.0 goes on the release that earns the open-source reading of 1.0: bring the tools you have, Fawkes fills the gaps, with a stability promise (owner, 2026-12-16) |
| R6 | Where does the full issue list live? | In GitHub milestones of the same names. This plan names only each milestone's goal issues |
| R7 | What is 0.7? | A single pane of glass: the service catalog plus value stream mapping from issue to production (owner, 2026-12-16) |
| R8 | What comes after 1.0? | Software factory before Scale. Each feature or value function is its own minor release, 1.1, 1.2 and so on (owner, 2026-12-16) |
| R9 | Which tools, in what order? | Suite 1 in 0.8: GitLab, Jira, Jenkins, Datadog, PagerDuty (owner, 2026-12-16). Suite 2 and the cloud provider suites in 1.x steps (owner, 2026-12-16; table below) |
| R11 | What are 0.7 and 1.0 called? | 0.7 Heads-up display, 1.0 Come as you are (owner, 2026-12-16) |
| R12 | Is the value stream map its own release? | Only if it's too large for 0.7; then it becomes the next minor and later milestones move up one (owner, 2026-12-16) |
| R10 | Housekeeping | #1805 retitled to the 0.4 to 0.6 milestones, #2304 closed as superseded (owner, 2026-12-16) |

## Milestones

```text
0.4 Golden paths you can trust ─► 0.5 Self-serve delivery ─► 0.6 Install from releases
  ─► 0.7 Heads-up display ─► 0.8 Live status ─► 1.0 Come as you are
  ─► 1.x: Software factory steps and More tools and clouds, one minor each ─► Scale
                                        (Continuous improvement runs beside all of them)
```

Each milestone ships when its criteria have evidence linked on their issues: a CI run, a
PipelineRun, an Argo CD sync, or a Grafana screenshot from a live query. A merged PR is not
evidence. Patch releases carry on in between. Issues stay under two days of agent work and
PRs under 400 lines.

| Milestone | Value | Closes | Goal issues |
| --- | --- | --- | --- |
| **0.4 Golden paths you can trust** | Python, Java and JavaScript services go from commit to staging on verified paths; every UI is behind GitHub sign-in; no high or critical finding in any deployed image | AC-BETA-02, 04, 06 | #2992, #3052, #3054, #3058 |
| **0.5 Self-serve delivery** | A developer who isn't a maintainer scaffolds in Backstage and ships to production through a reviewed promotion; DORA shows real per-service numbers | AC-BETA-01, 05 | #2354, #3053, #3057, #2355 |
| **0.6 Install from releases** | An empty Azure subscription becomes a working Fawkes from tagged releases, through CI-gated apply only; docs match what was built | AC-BETA-03, 07 | #2353, #2636 |
| **0.7 Heads-up display** | A single pane of glass: every service has one Backstage page linking its repo, pipeline, board, image, dashboards and on-call in the team's own tools, and a value stream map from issue to production with flow metrics | AC-CP-01, 05 | #3177; config system #3076; VSM service (ADR-027) |
| **0.8 Live status** | That page and the value stream show live data from tool suite 1: GitLab, Jira, Jenkins, Datadog, PagerDuty | AC-CP-02 | #3178; #2976 |
| **1.0 Come as you are** | Bring the tools you have; Fawkes fills the gaps (no observability, a thin security plane, no CI/CD). DORA for services built by tools Fawkes doesn't run, plus the 1.x stability promise | AC-CP-03, 04, AC-1.0-01, 02 | #3179, #3180, #3184 |
| **Software factory** (1.x) | Prompt to production, with agents doing the work behind gates; each feature or value function ships as its own minor | Spec to write | #3181; #3129 |
| **1.x More tools and clouds** | Tool suite 2, then the cloud providers' own planes (Azure, then AWS, then GCP), each its own minor | Per suite, in the goal issues | #3185, #3186 |
| **Scale** | Separate production cluster, SLOs, load proven, serverless on Kubernetes, EKS | Spec to write | #2356, #1806 |
| **Continuous improvement** | The way Fawkes is built keeps getting measurably better | Standing | #2748, #3182, #3183 |

Epic #1805, retitled "Delivery you can trust", is the epic for 0.4 to 0.6 and closes on AC-BETA-01 to 07.

### Control-plane criteria (draft)

The control plane adopts a team's tools in three depths, each useful without the next.

- **AC-CP-01 (0.7).** A non-maintainer registers a repo Fawkes didn't create in under 10
  minutes, following a doc in `docs/`. Its page links to at least five of the tool
  categories below. Nothing is installed in the team's tools.
- **AC-CP-05 (0.7).** Each service's page shows its value stream from issue to production
  (work item, commit, PR, build, staging, production), with time in each stage and flow
  metrics (lead time, cycle time, WIP, throughput). In 0.7 the map uses data Fawkes already
  has (GitHub, Tekton, Argo CD) and links stages held in other tools. Their data joins in 0.8.
  The VSM service exists (`services/vsm`, ADR-027, ADR-029), but its manifests are parked in
  `platform/apps-deferred/vsm-service/`, so nothing deploys it today.
- **AC-CP-02 (0.8).** For one non-Fawkes tool in each of source, planning, CI and
  observability, the service page shows live status from the tool's API. Read-only tokens
  come from OpenBao through External Secrets. No UI is reachable without sign-in (#2437).
- **AC-CP-03 (1.0).** A service built and deployed by a non-Fawkes CI/CD tool shows
  deployment frequency, lead time and change failure rate on the DORA dashboard, from
  CDEvents or OpenTelemetry events fed into the existing recording rules (ADR-038).
- **AC-CP-04 (1.0).** An adopter doc lists every supported tool, its depth (link, status,
  DORA) and the standard it uses; a test fails when the doc and the shipped config disagree.
- **AC-1.0-01 (1.0).** The stability promise: an upgrade from the previous minor release
  runs in CI against what adopters pin (Terraform modules, Helm charts, Argo CD root app),
  and a deprecation policy is published. Within 1.x those artifacts don't break.
- **AC-1.0-02 (1.0).** Fawkes fills the gaps: for each category the adopter leaves empty in
  the deployment configuration, Fawkes runs its own component and the service page shows it
  like a team's own tool. A gap report says which categories the team covers, which Fawkes
  covers and which nobody does.

| Category | Standard or common API | Fawkes fills the gap with | Suite 1 (0.8) | Suite 2 (1.x) | Later |
| --- | --- | --- | --- | --- | --- |
| Source control | Git, SCM REST APIs, webhooks | GitHub | GitLab | Bitbucket | |
| Container registry | OCI Distribution API | GHCR | (GitLab registry) | Harbor, Artifactory | Docker Hub |
| Planning | REST APIs | GitHub Issues/Projects | Jira | Linear | |
| CI | CDEvents, vendor REST APIs | Tekton | Jenkins, GitLab CI | GitHub Actions | CircleCI |
| CD | CDEvents, vendor REST APIs | Argo CD | | Flux | Spinnaker, Octopus |
| Observability | OpenTelemetry, PromQL | Prometheus, Grafana, Loki, Tempo (uFawkesObs) | Datadog | New Relic | Dynatrace, Splunk |
| Incidents and on-call | Vendor REST APIs, webhooks | Grafana alerting | PagerDuty | Opsgenie | incident.io |
| Code quality and security | SARIF, vendor REST APIs | Trivy, cosign, Kyverno, gitleaks (uFawkesSec) | | SonarQube, Snyk | |
| Cloud resources and cost | Cloud provider APIs | Fawkes's Terraform state (`infra/`) | | (cloud suites) | |

Why suite 2 looks like this: GitHub Actions matters because many teams on GitHub build there
and not in Tekton. Flux is the other common GitOps engine. Linear, New Relic, Opsgenie,
SonarQube and Snyk round out the second most common choice in each category. These are
judgments from general industry knowledge, not survey data.

### Cloud provider suites

Each cloud brings a whole suite of planes, so each is integrated as a suite, in its own 1.x
minor: Azure first (Fawkes runs on AKS), then AWS, then GCP (#3186). Where a plane is
missing, Fawkes fills the gap (AC-1.0-02). This is about showing a cloud's own planes on the
heads-up display. Running Fawkes itself on EKS or GKE is Scale (#2356, #2413, #2691).

| Plane | Azure | AWS | GCP |
| --- | --- | --- | --- |
| Source, planning, CI/CD | Azure DevOps (Repos, Boards, Pipelines) | CodeBuild, CodePipeline, CodeDeploy | Cloud Build, Cloud Deploy |
| Registry | ACR | ECR | Artifact Registry |
| Observability | Azure Monitor, Application Insights | CloudWatch, X-Ray | Cloud Monitoring, Logging, Trace |
| Security | Defender for Cloud | Security Hub, GuardDuty, Inspector | Security Command Center |
| Resources and cost | Resource Graph, Cost Management | Config, Resource Explorer, Cost Explorer | Cloud Asset Inventory, Billing |

Product names are from general knowledge; #3186 checks each against the provider's docs
before scoping.

Whether a maintained Backstage plugin exists for each tool is **not verified**; the 0.7 goal
checks before anything is promised. Spec decision C11 (GitHub only) holds through 0.6 and is
relaxed one category at a time from 0.7. The deployment configuration file (#3076 to #3081)
is how an adopter names their tools.

## Golden-path catalog

Fawkes has Python, Java and Node.js service paths, plus `slo` and `tekton-otel` add-ons.
Demand is an estimate from general industry knowledge, not research done for this plan.
Each path follows the same pattern: a reference repo `paruff/<name>-fawkes-path` and its
`-gitops` repo pass `golden-path-verification`, and the Backstage template scaffolds what the
reference repo runs. A path ships in whichever milestone it's ready for.

| Golden path | Demand | Builds on | Milestone | Issue |
| --- | --- | --- | --- | --- |
| Backend API service (Python, Java, Node.js) | High | Exists | 0.4 | #2992 |
| Web frontend (static or SSR, cached) | High | Node.js path | Beside 0.7 | #3127 |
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
| **Skills** | 37 skill families in `.agents/skills/` with a linter; 156 skills still carry schema warnings on the allowlist. The linter needs Python 3.10+ and fails on the system 3.9 | Graduate the rest; strict mode; routing baseline; rework per skill; lint runs on any Python | #2748, #2741, #3059 to #3062, #3176 |
| **Agents** | `planner`, `builder`, `verifier`, `operator` in `.agents/agents/`, with name, description and `mode` only. Not exposed to Claude Code (no `.claude/agents/`) | Frontmatter that sets boundaries: allowed tools, paths each may write, what it must hand off, model tier | #3182 |
| **Commands** | Nine tool commands (`argocd-diff`, `helm-template`, …). None guide the process | Commands for each step: intent, spec, plan, build, verify, review, ship | #3182 |
| **Review** | [`REVIEW.md`](../../../REVIEW.md) points at the suite rules and lists checks | Failure modes per area, risk tiers set by the change, skip paths, nit cap, round cap, every finding answered | #3175 (written), #3183 (enforced) |
| **Learning loop** | Session learning log in the PRD; `[improvement]` issues | Every revert or incident becomes a review eval case; repeated review comments move into a skill, lint rule, `AGENTS.md` or `REVIEW.md` | #3183; #2977 to #2980, #3172 |

## Open questions for the owner

| ID | Question | My default |
| --- | --- | --- |
| Q8 | How are the 1.x minors ordered between the Software factory steps and the More tools and clouds suites? | Alternate: Software factory spec and first step (prompt to production), then the Azure suite, then the next factory step, and so on |

Q1 to Q7 were answered on 2026-12-16 and are recorded as R5 and R7 to R12.

## What this plan doesn't do

- It doesn't change the AC-BETA criteria or their evidence rules.
- It lists goal issues, not tasks. Every open issue is assigned to a GitHub milestone of the same name (done 2026-12-16; #2304 waits on Q4). The 15 older milestones held only closed issues and were closed.
- It doesn't edit the uFawkes.dev suite plan. Phase 7 there should link this plan.
