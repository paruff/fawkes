# Spec: the 0.7 service page and value stream map

**Traces to:** [`intent.md`](intent.md), #3177. Plan tasks 1 and 2.

## What 0.7 shows

1. **One page per service.** Each Backstage component page shows a "Tools" card listing the service's links, grouped by the roadmap's categories: source control, container registry, planning, CI, CD, observability, incidents and on-call, code quality and security.
2. **Links only, no credentials.** The links come from the entity's `metadata.links` (url, title, icon, type) and the well-known `backstage.io/source-location` annotation. Both work for every tool in the table below and need no token, proxy or backend plugin. That is why 0.7 promises links, not plugin views (decision D1).
3. **Five categories minimum.** A registered service shows links in at least five categories (AC-CP-01). `type` on each link names its category, so a test can count them.
4. **Value stream map** (AC-CP-05). Six stages: work item, commit, pull request, build, deploy to staging, promotion to production. The map shows time in each stage, plus four flow metrics: lead time, cycle time, work in progress and throughput.
5. **0.7 data sources.** GitHub issues and pull requests, Tekton PipelineRuns, and Argo CD sync history. A stage held in another tool (Jira, Jenkins) appears as a link in 0.7, and its data feeds the map from 0.8.

## Plugin check (task 1, 22 Dec 2026)

Versions, dates and licences were read from the npm registry. Annotations come from each plugin's README or published code. "Maintained" means a publish within the last 12 months. "Credentials" means the plugin needs a token, proxy entry or backend plugin to show anything.

| Category | Tool | Plugin | Latest (date) | Annotation | Credentials | Status |
|---|---|---|---|---|---|---|
| Source control | GitHub | `@roadiehq/backstage-plugin-github-insights` | 3.7.0 (2026-12-15) | `github.com/project-slug` | yes | maintained |
| Source control | GitLab | `@immobiliarelabs/backstage-plugin-gitlab` | 2.1.3 (2026-06-26) | `gitlab.com/project-slug` | yes | maintained |
| Source control | Bitbucket | `@backstage-community/plugin-bitbucket-pull-requests` | 4.0.0 (2026-10-07) | `bitbucket.org/repo-slug` | yes | maintained |
| Source control | Azure Repos | `@backstage-community/plugin-azure-devops` | 0.38.2 (2026-12-10) | `dev.azure.com/project-repo` | yes | maintained |
| Container registry | GHCR | none found | | | | links only |
| Container registry | Harbor | `@digitalist-open-cloud/backstage-plugin-harbor` | 0.9.0 (2025-09-04) | `goharbor.io/repository-slug` | yes | stale |
| Container registry | Docker Hub | `@workm8/backstage-docker-tags` | 1.1.0-alpha (2024-07-22) | unverified | private repos | stale |
| Container registry | ECR | `@aws/amazon-ecr-plugin-for-backstage` | 0.3.0 (2026-08-06) | `aws.amazon.com/amazon-ecr-arn` | yes | maintained |
| Container registry | ACR | `@backstage-community/plugin-acr` | 1.31.0 (2026-12-21) | `azure-container-registry/repository-name` | yes | maintained |
| Container registry | Artifactory | `@backstage-community/plugin-jfrog-artifactory` | 2.3.0 (2026-12-21) | `jfrog-artifactory/image-name` | private repos | maintained |
| Planning | Jira | `@roadiehq/backstage-plugin-jira` | 2.17.0 (2026-10-26) | `jira/project-key` | yes | maintained |
| Planning | GitHub Issues | `@backstage-community/plugin-github-issues` | 1.7.1 (2026-12-10) | `github.com/project-slug` | yes | maintained (no Projects) |
| Planning | Linear | none found | | | | links only |
| Planning | Azure Boards | none found | | | | links only |
| CI | GitHub Actions | `@backstage-community/plugin-github-actions` | 1.7.1 (2026-12-10) | `github.com/project-slug` | yes | maintained |
| CI | GitLab CI | `@immobiliarelabs/backstage-plugin-gitlab` | 2.1.3 (2026-06-26) | `gitlab.com/project-slug` | yes | maintained |
| CI | Jenkins | `@backstage-community/plugin-jenkins` | 0.37.1 (2026-12-10) | `jenkins.io/job-full-name` | yes | maintained |
| CI | Azure Pipelines | `@backstage-community/plugin-azure-devops` | 0.38.2 (2026-12-10) | `dev.azure.com/project-repo` | yes | maintained |
| CI | CircleCI | `@circleci/backstage-plugin` | 0.1.1 (2023-09-21) | `circleci.com/project-slug` | yes | stale |
| CI | Tekton | `@backstage-community/plugin-tekton` | 4.3.0 (2026-12-21) | `backstage.io/kubernetes-id` | yes | maintained |
| CD | Argo CD | `@roadiehq/backstage-plugin-argo-cd` | 2.14.0 (2026-12-08) | `argocd/app-name` | yes | maintained |
| CD | Flux | `@backstage-community/plugin-flux` | 0.3.10 (2026-12-02) | `backstage.io/kubernetes-id` | yes | maintained |
| CD | Spinnaker | none found | | | | links only |
| CD | Octopus | `@backstage-community/plugin-octopus-deploy` | 0.16.0 (2026-11-29) | `octopus.com/project-id` | yes | maintained |
| Observability | Prometheus | `@roadiehq/backstage-plugin-prometheus` | 3.4.1 (2026-10-02) | `prometheus.io/rule` | proxy | maintained |
| Observability | Grafana | `@backstage-community/plugin-grafana` | 1.3.1 (2026-12-10) | `grafana/dashboard-selector` | proxy, token unverified | maintained |
| Observability | Datadog | `@roadiehq/backstage-plugin-datadog` | 2.8.0 (2026-09-29) | `datadoghq.com/dashboard-url` | no (embedded dashboard) | maintained |
| Observability | New Relic | `@backstage-community/plugin-newrelic-dashboard` | 0.30.1 (2026-12-10) | `newrelic.com/dashboard-guid` | yes | maintained |
| Observability | Dynatrace | `@backstage-community/plugin-dynatrace` | 11.0.0 (2026-12-10) | `dynatrace.com/dynatrace-entity-id` | yes | maintained |
| Observability | Splunk | none found (Splunk On-Call only) | | | | links only |
| Incidents | PagerDuty | `@pagerduty/backstage-plugin` | 0.21.1 (2026-11-16) | `pagerduty.com/service-id` | yes | maintained |
| Incidents | Opsgenie | `@k-phoen/backstage-plugin-opsgenie` | 0.6.6 (2023-03-02) | `opsgenie.com/component-selector` | yes | stale |
| Incidents | incident.io | `@incident-io/backstage` | 0.3.0 (2026-10-06) | `incident.io/external-id` | yes | maintained |
| Incidents | Grafana OnCall | none found | | | | links only |
| Code quality | SonarQube | `@backstage-community/plugin-sonarqube` | 1.5.1 (2026-12-10) | `sonarqube.org/project-key` | yes | maintained |
| Code quality | Snyk | `backstage-plugin-snyk` | 2.5.10 (2026-02-03) | `snyk.io/org-id` | yes | maintained |
| Code quality | Trivy | none confirmed (the Sanity Labs plugin is deprecated) | | | | links only |
| Code quality | Dependabot | `@roadiehq/backstage-plugin-security-insights` | 3.4.1 (2026-10-02) | `github.com/project-slug` | yes | maintained |

Every listed plugin is Apache-2.0 except Opsgenie's, which is MIT. "None found" means nothing turned up on npm, the Backstage plugin directory or a web search, not that no plugin can exist. Plugin source repositories were not readable from here, so open issues and project health beyond publish dates were not checked.

**What the table means for 0.7.** Every tool has a link. Almost every plugin view needs credentials, so plugin views belong to 0.8 (AC-CP-02, read-only tokens from OpenBao). Container registry, planning and on-call have maintained plugins for only half their tools, so links stay the floor there even after 0.8.

## Decisions

- **D1.** 0.7 shows links, not plugin views. Plugin views start in 0.8 with read-only tokens.
- **D2.** VSM is a module of the DevEx service, not its own deployment (owner, 2026-12-18; recorded on #3177).
- **D3.** A link's `type` is its roadmap category (for example `ci`, `on-call`), so the card groups links and the test counts categories.
- **D4.** Teams name their tools in the deployment configuration file (#3076). The template and the registration doc turn those names into `metadata.links`. Until #3076's ADR lands, the registration doc has teams write the links by hand.

## Open questions for the owner

1. D1: are links-only acceptable for 0.7, with plugin views in 0.8?
2. The "Tools" card and the VSM page need a Backstage app we build. The deployed instance runs the upstream image, which has no app source in this repo (finding on #1949). Should the 0.7 build wait for the image that #3463 introduces, or start its own?
3. Are the six VSM stages and four flow metrics above the right set, or should review time (PR opened to merged) be its own stage?

## Acceptance criteria

1. **AC-CP-01 (0.7).** A non-maintainer registers a repo Fawkes didn't create in under 10 minutes, following a doc in `docs/`. Its page shows links in at least five categories. Evidence: their account and a screenshot on #3177.
2. **Template test.** A unit test renders a catalog entity for a non-Fawkes repo and counts at least five distinct link `type`s from the roadmap's categories.
3. **AC-CP-05 (0.7).** The VSM page renders the six stages and four flow metrics from a fixture (Jest). On the cluster, the python-fawkes-path page shows its value stream from GitHub, Tekton and Argo CD data (the Cluster sub-issue in `plan.md`, task 6).
4. **No credentials.** Nothing added for 0.7 needs a token, proxy entry or backend plugin. Test: the 0.7 `appConfig` diff adds no `proxy` endpoints.
