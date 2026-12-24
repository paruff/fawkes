# ADR-043: Sign in to ArgoCD, Grafana and Backstage with GitHub identities, using ArgoCD's bundled Dex

> **Status:** Proposed
> **Date:** 2026-12-11
> **Author:** AI-assisted, awaiting approval by Phil Ruff (security and RBAC need human approval)
> **DORA Capability:** Cap 6: Quality internal platforms
> **Dojo Module:** not applicable

**Added to 2026-12-24 (#3463):** Backstage also signs people in through ArgoCD's Dex, beside the
GitHub auth provider described here. See
[ADR-047](ADR-047-backstage-sign-in-and-app-repo.md).

## Context

AC-BETA-04 (#2190): the adopter's team signs in to ArgoCD, Grafana and Backstage with their GitHub
identities. Developers can promote to staging; promotion to production needs an approver role.
Today ArgoCD's Dex is disabled (`infra/terraform/argocd/values.yaml`), and the other two apps
have no shared identity. Backstage sign-in is out of scope for #2354 and lands here.

## Decision

Fawkes will use GitHub as the single identity provider. ArgoCD signs in through its bundled Dex
with the GitHub connector. Grafana uses its native GitHub OAuth. Backstage uses its GitHub auth
provider. Access comes from GitHub team membership in the adopter's organisation:

| GitHub team | ArgoCD role | Can do |
| --- | --- | --- |
| `developers` | `role:developer` | View all; sync staging applications |
| `approvers` | `role:approver` | Everything `developer` can, plus sync production applications |

Production promotion stays a reviewed pull request to the GitOps repo; the `approver` role is
what lets a person run the production sync. Client IDs and secrets live in OpenBao and reach the
cluster through External Secrets (`platform/apps/openbao-secrets/`).

### Adopter stand-in

`paruff` is a personal GitHub account, which has no teams. For AC-BETA-04 and #2355 the stand-in
adopter is `paruff/prei`, so its owner creates a GitHub organisation (name to be recorded here)
with the `developers` and `approvers` teams, and transfers or forks `prei` into it. The
non-maintainer developer is `deilert00`, an existing `prei` collaborator, added to `developers` only. A real
adopter already has an organisation, so nothing here is specific to the stand-in.

## Rationale

- Dex ships with ArgoCD, so no extra workload or chart dependency is added.
- The adopter already holds GitHub identities; no second user store to run or offboard from.
- Team-to-role mapping keeps the approver list in GitHub, where it is reviewed and audited.

## Consequences

**Positive:**

- One sign-in for all three apps; offboarding is removing a GitHub team member.
- Production sync is limited to a named role.

**Negative:**

- Sign-in depends on GitHub availability. The built-in `admin` account stays as break-glass,
  with its password in OpenBao.
- Grafana and Backstage each need their own GitHub OAuth app.

**For agents:**

- Agents must not enable Dex, edit `argocd-rbac-cm` or create OAuth apps without owner approval.
- Agents must never commit client secrets; use OpenBao and ExternalSecret only.

## Alternatives Considered

| Option | Why Rejected |
| --- | --- |
| Keycloak as a shared IdP | Another stateful workload to run and upgrade, and the adopter has no identities outside GitHub. |
| Authelia | Named in #2190 as the role to fill; heavier than needed when every user already has GitHub. |
| Per-app local accounts | No single offboarding point; fails AC-BETA-04. |
