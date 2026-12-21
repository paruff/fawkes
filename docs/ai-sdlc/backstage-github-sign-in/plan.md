# Plan: GitHub sign-in to Backstage (#2190)

## Problem

The running Backstage never turns on GitHub sign-in. Its config is the image's `app-config.yaml` plus the
`appConfig` in `platform/apps/backstage/backstage-application.yaml`. The `auth.providers.github` block lives in
`platform/apps/backstage/app-config.yaml`, a ConfigMap nothing deploys or mounts. The catalog rules allow only
Component, API, Template and Location, so a User entity would be dropped as well. The owner asked for this change on
2026-12-21. It edits an Argo CD Application, which AGENTS.md §6 leaves to the owner.

## Change

- `appConfig.auth.providers.github.production`: client ID and secret from `backstage-github-oauth` (already
  injected as `AUTH_GITHUB_CLIENT_*`), resolver `usernameMatchingUserEntityName`.
- `app.baseUrl` and `backend.baseUrl` (plus CORS): `http://localhost:7007`. GitHub redirects to it, and Backstage is
  reached by port-forward until the ingress lands (#2629), which moves them to its host.
- A catalog location for `catalog/org.yaml` with its own rule allowing only User and Group. The global rules are
  unchanged, so no service repo can add a member.
- `catalog/org.yaml`: groups `developers`, `approvers` and `platform-team`, and the owner as a User.

Owner's step: add `http://localhost:7007/api/auth/github/handler/frame` to the GitHub OAuth app's callbacks.

## Verification Strategy

- Unit: `tests/unit/test_backstage_sign_in.py` checks the provider, resolver, location rule, org file and base URLs.
  The existing Backstage value tests still pass.
- Live (owner, after sync): port-forward, open http://localhost:7007, sign in with GitHub as `paruff` and see the
  catalog. A GitHub user with no entity in `catalog/org.yaml` is refused. Not verified here: whether the stock image's
  sign-in page shows a GitHub button for a provider configured this way.
