# ADR-047: Backstage signs people in through Argo CD's Dex or GitHub directly, from its own app repo

> **Status:** Proposed
> **Date:** 2026-12-24
> **Author:** AI-assisted, awaiting approval by Phil Ruff (auth needs human approval)
> **DORA Capability:** Cap 6: Quality internal platforms
> **Dojo Module:** not applicable

## Context

Nobody can sign in to Backstage (#3463). The stock image's sign-in page offers only a guest login,
which production turns off, so every API call returns 401. The page is compiled into the frontend,
so fixing it means building our own app.

ADR-043 (Proposed) makes GitHub the only source of identities, and says Backstage uses its GitHub
auth provider with its own GitHub OAuth app. On 2026-12-22 the owner chose Dex for Backstage
instead, as Argo CD does ([spec](../ai-sdlc/backstage-sign-in/spec.md), D1 and D2). That
contradicted ADR-043. Asked how to settle it, the owner chose on 2026-12-24 to offer both buttons.

A Backstage app is hundreds of files plus a lockfile, over this repo's gates of 400 lines and 5
files per PR.

## Decision

**Identity.** The Backstage sign-in page offers two routes, and no guest login:

| Button | How it works | Who checks the team |
| --- | --- | --- |
| Dex | Argo CD's bundled Dex, with a static client for Backstage. Dex signs the person in with GitHub. | Dex: its GitHub connector admits only the `uFawkes` teams `developers` and `approvers` |
| GitHub | Backstage's GitHub auth provider, with its own GitHub OAuth app, as ADR-043 says | Backstage, in a sign-in resolver we must add |

GitHub stays the only source of identities. Two rules hold on both routes:

1. **Same people.** Only members of `developers` or `approvers` get in (spec D4). Backstage's GitHub
   provider documents no organisation or team setting, so the GitHub button stays off in any deployed
   Backstage until its resolver checks team membership and a test shows an outsider refused.
2. **Same user.** Both routes resolve to the one `User` entity in `catalog/org.yaml`, and refuse a
   person who has none. `dangerouslyAllowSignInWithoutUserInCatalog` stays unset.

**Home of the app.** The Backstage app lives in `uFawkes/fawkes-backstage`, a private repo: the
frontend, backend, `Dockerfile` and base config. This repo keeps what deploys it: the Argo CD
`Application`, the Dex client, the ExternalSecrets and `catalog/org.yaml`.

### State on 2026-12-24

- `uFawkes/fawkes-backstage` exists. It holds a Backstage 1.58.0 app that offers Dex only; the
  GitHub auth module was removed from it. It has no CI workflow, and no image is deployed from it.
- This repo's `Application` still runs the stock 1.55.2 image with the GitHub provider configured.
- Argo CD's Dex has a static client for Grafana (#3574) and none for Backstage yet.

## Rationale

- The Dex route adds no workload: Dex already runs, with the GitHub connector and team filter in place.
- The GitHub route keeps ADR-043's Backstage lines true, and does not depend on Argo CD's Dex. If
  Dex is down, people can still reach Backstage.
- A separate repo keeps the scaffold and lockfile out of this repo's PR gates, and lets the app take
  Backstage releases on its own schedule. The owner had already allowed one (#2629).

## Consequences

**Positive:**

- People who use Argo CD sign in to Backstage the same way.
- The app's dependency updates and scans don't touch this repo.

**Negative:**

- Two routes to configure, test and keep to the same rule. The GitHub route needs a second OAuth
  app and secret, and a team check we write and maintain.
- Until that team check exists, `catalog/org.yaml` is the GitHub route's only gate. Someone removed
  from the GitHub team but still in that file could sign in.
- Changes that span the app and its deployment need a PR in each repo.
- People on the Dex route sign in again after a page reload. Dex 2.46.0, which Argo CD 3.6.6 runs,
  can stop for every client on a refresh request
  ([dexidp/dex#5017](https://github.com/dexidp/dex/issues/5017)), so the app doesn't ask for one.

**Not proven yet:**

- That Dex's `preferred_username` claim carries the GitHub login (spec Q3). The app relies on it; it
  has been tested only with a local Dex and a password login. If the claim differs, the Dex route
  refuses everyone.
- That both buttons give the same person the same Backstage user. By the code they should: the app's
  Dex resolver and Backstage's stock GitHub resolver each look up a `User` entity named after the
  GitHub login. The GitHub button isn't built yet, so no one has signed in both ways.
- That the GitHub route can check team membership. It probably needs the `read:org` scope and the
  organisation's approval of the OAuth app.
- Both routes match on a GitHub username, which can change hands. Backstage's
  [GitHub provider docs](https://backstage.io/docs/auth/github/provider/) prefer the fixed user ID.

**For agents:**

- Agents MUST NOT turn on the GitHub button in a deployed Backstage before rule 1 is met.
- Agents MUST NOT change Argo CD's Dex connector to suit Backstage; add a static client only.
- Agents MUST NOT add the `offline_access` scope while Argo CD runs Dex 2.46.0 or 2.46.1.
- Agents must never commit client secrets; use OpenBao and ExternalSecret only (ADR-043).

## Alternatives Considered

| Option | Trade-off, and why not chosen |
| --- | --- |
| Dex only | One route, one team check and no extra OAuth app or secret: the least to run, and what the spec approved on 2026-12-22. Backstage sign-in then stops whenever Argo CD's Dex does. The owner chose both buttons. |
| GitHub only (ADR-043 as written) | No dependency on Argo CD's Dex. Needs its own OAuth app, and the provider has no team filter. The owner asked for Dex. |
| A second Dex for Backstage | Separates Backstage from Argo CD's sign-in, but it is one more component to run (spec Q1). |
| Keep the stock image | Its sign-in page can't be configured to offer anything but guest. |
| The app in this repo (`platform/apps/backstage/image/`) | One repo and one PR per change, but the scaffold needs a `large-pr-approved` exception, and so could each upgrade. |

## Related

- Adds to [ADR-043](ADR-043-sso-github-identities.md), itself still Proposed. Its decision is unchanged.
- Plan: [`docs/ai-sdlc/backstage-sign-in/plan.md`](../ai-sdlc/backstage-sign-in/plan.md).
- Issues: #3463, #2190, #2629, #3229.
