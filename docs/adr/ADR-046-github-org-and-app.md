# ADR-046: Fawkes runs in a GitHub organisation, with one GitHub App for Backstage and the pipeline

> **Status:** Proposed
> **Date:** 2026-12-21
> **Author:** AI-assisted, awaiting approval by Phil Ruff (auth and secrets need human approval)
> **DORA Capability:** Cap 6: Quality internal platforms
> **Dojo Module:** not applicable

## Context

The python-service template creates two repos per service (the service and `<repo>-gitops`)
and opens the onboarding PR on the platform repo (#2599). Two long-lived personal access
tokens do this work today:

- Backstage's `GITHUB_TOKEN` (Secret `backstage-github-credentials`) creates the repos, their
  push webhook and the onboarding PR.
- The fine-grained token in `tekton-gitops-github-token` pushes image tags to each gitops repo
  and merges promotion PRs. A new gitops repo fails with "Write access to repository not granted"
  until a person adds it to the token (runbook step 4, #2600).

The repos live under a personal account. A GitHub App would replace both tokens with
short-lived installation tokens, but Backstage's GitHub App integration is built for
organisation repositories, not personal ones, and creating a repository with an installation
token needs the App's Administration write permission on an organisation install. ADR-043
already assumes an adopter organisation, with `developers` and `approvers` teams for sign-in.
Moving Fawkes into the `uFawkes` organisation is planned.

## Decision

A Fawkes deployment runs in a GitHub organisation (for this deployment, `uFawkes`). One
GitHub App, owned by that organisation and installed on all its repositories, is the only
GitHub identity that Backstage and the pipeline use:

| Permission | Access | Needed for |
| --- | --- | --- |
| Administration | read and write | creating the service and gitops repos |
| Contents | read and write | publishing skeletons, pushing image tags |
| Pull requests | read and write | the onboarding PR, promotion PRs |
| Webhooks | read and write | the push webhook on each service repo |
| Workflows | read and write | skeletons that include `.github/workflows/` |
| Metadata | read | required by GitHub |

The App's credentials live in OpenBao and reach the cluster through External Secrets.
Backstage's `integrations.github` uses the App; the templates' `RepoUrlPicker` allows only the
organisation as owner; the Tekton promote step mints a one-hour installation token. Both
personal access tokens are then revoked.

## Rationale

- An organisation is how an adopter runs a platform: repos, teams (ADR-043) and the App belong
  to the organisation, not to one person, and survive people leaving.
- Installation tokens expire after an hour and are scoped to the App's permissions, replacing
  two long-lived personal tokens (also the goal of #2600).
- "All repositories" on an organisation install covers every new repo with no manual step,
  which is what #2599 needs for hands-free scaffolding.
- Widening the existing fine-grained token to all repositories (the stopgap considered) would
  extend a long-lived token to every repo its owner has, which this decision removes anyway.

## Consequences

**Positive:**

- A scaffolded service reaches staging with no manual GitHub access change.
- No long-lived GitHub token in OpenBao for Backstage or the pipeline.
- One place to review what the platform may do on GitHub: the App's permission list.

**Negative:**

- The repos must move into the organisation first, and only an organisation owner can create
  and install the App.
- The App's private key is a long-lived secret of its own; it stays in OpenBao and is rotated
  like any other (`docs/how-to/security/rotate-vault-secrets.md`).
- Administration write is broad: the App could delete repositories. Only Backstage and the
  promote step hold its credentials.

**For agents:**

- Agents MUST NOT add a personal access token for Backstage or the pipeline; use the App.
- Agents MUST NOT widen the App's permissions or install it on more than the organisation
  without the owner's approval.
- Agents MUST NOT put the App's private key or IDs in Git; they live in OpenBao.

## Alternatives Considered

| Option | Why Rejected |
| --- | --- |
| Fine-grained token set to "All repositories" | Quick, but a long-lived token that reaches every repo its owner has, personal ones included. |
| Add each new gitops repo to the token by hand | Today's runbook step 4; blocks hands-free scaffolding. |
| GitHub App installed on the personal account | Backstage's App integration targets organisation repos, and creating repos with an installation token needs an organisation install. |
| One App per component (Backstage, Tekton) | Two keys to rotate and two permission sets to review, for the same repos. |

## Implementation

Tracked in #3380:

- [ ] Owner: move the repos into `uFawkes`; create and install the App
- [ ] App credentials in OpenBao, ExternalSecrets for Backstage and Tekton
- [ ] Backstage `integrations.github` on the App; `RepoUrlPicker` limited to the organisation
- [ ] Tekton promote step mints an installation token (replaces #2600's token part)
- [ ] Runbook, preflight script and `docs/MULTI_PROVIDER_SETUP.md` updated; both personal tokens revoked
- [ ] Live check: a fresh scaffold reaches staging (#2599 task 6)
