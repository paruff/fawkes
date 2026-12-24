# Spec: Backstage sign-in through Dex or GitHub, in an image we build

**Issue:** #3463 | **Epic:** #3229 | **Status:** approved by the owner on 2026-12-22 (in chat), decisions D1 to D5 as
then proposed, for Dex only. **Amended 2026-12-24:** the owner chose to offer both buttons, Dex and GitHub. The rest of the
amendment is proposed and awaits the owner's review; see [Changes since the approval](#changes-since-the-approval-2026-12-24).
Status lives on [Project #7](https://github.com/users/paruff/projects/7), not here.

## Changes since the approval (2026-12-24)

| Where | Approved on 2026-12-22 | Now | Basis |
| --- | --- | --- | --- |
| D1, D3, AC1 | Dex is the only button | Dex and GitHub, side by side | Owner's choice, 2026-12-24 ([ADR-047](../../adr/ADR-047-backstage-sign-in-and-app-repo.md)) |
| D4 | One rule, enforced by Dex | Same rule; the GitHub button must check the teams itself, and stays off until it does | Proposed: Dex's team filter doesn't cover the GitHub button |
| D5 | Image home not named | Built in `uFawkes/fawkes-backstage` | Owner's task for ADR-047; the repo exists |
| AC2, AC3 | One sign-in to test | Tested on each button; AC3 also covers an org member outside both teams | Proposed: follows from D1 and D4 |
| Q3 | To be settled in task 3 | Claim chosen, live login still to do | fawkes-backstage PR 1 |
| Q4, AC6 | Kyverno checks the image's signature | It doesn't in the `fawkes` namespace; the signature is checked by hand | Proposed: the policy matches only `staging` and `prod` |
| AC7 | The Dex client secret | Also the session secret and the GitHub OAuth app's secret | Proposed: both are needed now |
| Q5 | Not there | How the GitHub button checks the teams | New, open |

## What was observed (2026-12-22, `fawkes-dev-aks`)

| Fact | Evidence |
| --- | --- |
| The deployed frontend offers only guest sign-in | `plugins/app/src/extensions/DefaultSignInPage.tsx` at Backstage v1.55.2 renders `<SignInPage providers={['guest']} />`; the served `module-backstage` bundle contains `providers:["guest"]` |
| The sign-in page is an extension an app can replace | the same file builds it with `SignInPageBlueprint` (`@backstage/plugin-app-react`) |
| The backend configures only GitHub sign-in, and guest is off in production | live ConfigMap `fawkes/backstage-app-config`: `auth.environment: production`, `auth.providers.github.production` with resolver `usernameMatchingUserEntityName` |
| Result: no identity, so 401 everywhere, no data leaked | pod logs show `/api/catalog/...`, `/api/permission/authorize`, `/notifications` all 401; anonymous `/api/catalog/entities` returns 401 |
| Argo CD already signs people in through its own Dex | `infra/azure-argocd/values-aks.yaml`: `dex.config` with a `github` connector, `orgs: uFawkes`, teams `developers` and `approvers` |
| Grafana signs in with GitHub directly, not Dex (true on 2026-12-22; it moved to Argo CD's Dex on 2026-12-23, #3574) | ADR-043, `tests/unit/test_grafana_sso.py` |
| Catalog and templates are already configured | `catalog.locations` lists `templates/location.yaml` and the python, java and nodejs `catalog-info.yaml` files |
| The pinned image matches published advisories | #2375 (7 high); the latest upstream release is v1.58.0 |

## Decisions

| ID | Question | Answer | Why |
| --- | --- | --- | --- |
| D1 | Which identity provider? | **Both buttons** (owner, 2026-12-24): Dex, with its GitHub connector limited to the `uFawkes` teams, and Backstage's own GitHub provider. GitHub is the only source of identities on both. Approved on 2026-12-22 as Dex only | The owner asked for Dex, as Argo CD does, then for both when Dex alone contradicted ADR-043 |
| D2 | Which Dex? | **Approved:** the Dex Argo CD already runs, with one added static client for Backstage (Q1) | No new component; reuses the OAuth app, the org filter and the OpenBao secret path |
| D3 | How does the login page get GitHub or Dex? | **Approved:** a custom Backstage app: our own frontend module replaces the sign-in page, and the backend adds the OIDC auth module. **Added 2026-12-24:** the page shows a GitHub button beside Dex, and the backend adds the GitHub auth module | The default page cannot be configured; it must be replaced |
| D4 | Who may sign in? | **Approved:** members of `uFawkes` teams `developers` and `approvers`; a Backstage `User` entity must exist for them (`catalog/org.yaml`). **Proposed 2026-12-24:** this holds on each button. Dex checks the teams for its own; the GitHub button stays off in a deployed Backstage until our resolver checks them (Q5) | Matches ADR-043 and Argo CD; "no team, no access". Backstage's GitHub provider documents no team setting |
| D5 | Image | **Approved:** built from a pinned upstream release (not `latest`) in `uFawkes/fawkes-backstage` (ADR-047), pushed to `ghcr.io/paruff/fawkes-backstage:<version>`, signed with cosign, pinned by digest in the Application. Also carries Python and MkDocs for TechDocs (`backstage-techdocs-image` plan) | Our own image is how #2375 and #2629 get a patched base |

## Questions and answers (2026-12-22)

- **Q1. Answered: yes.** Approved with the spec; the change still goes through a reviewed PR (`infra/` needs a second human reviewer). Checked in Argo CD's source (`util/dex/config.go`, `GenerateDexConfigYAML`): it prepends its own static clients and keeps any `staticClients` in `dex.config`, so adding one does not break Argo CD sign-in. Cluster runs Argo CD v3.6.6. Original question: may a static client for Backstage be added to Argo CD's `dex.config`? That edits Argo CD's configuration, so it needs owner approval. The alternative is a second Dex instance (more to run) or GitHub OAuth directly in Backstage (no Dex; the owner chose Dex).
- **Q2. Answered: yes, over the public URL.** `https://argocd.platform.ufawkes.dev/api/dex/.well-known/openid-configuration` returns the issuer, authorization, token, keys and userinfo endpoints with a trusted certificate. Original question: Argo CD's Dex issuer is `https://argocd.platform.ufawkes.dev/api/dex`. Can the Backstage pod reach it (public URL, or the in-cluster service), and does it need to trust the certificate?
- **Q3. Open, narrowed again.** Dex advertises `email`, `preferred_username`, `name` and `groups`. Task 3 built the app on `preferred_username` and tested it with a local Dex's password login (fawkes-backstage PR 1). Still to do: one live GitHub login through the real Dex, to prove the claim equals a `catalog/org.yaml` `User` name, with both an allowed and an outside account. Original question: which Dex claim maps to a Backstage `User`: `preferred_username` or `email`? Check what the Dex GitHub connector emits (`useLoginAsID`, `teamNameField`) against `catalog/org.yaml`.
- **Q4. Corrected 2026-12-24: the policy doesn't check Backstage.** `verify-golden-path-images` matches the image by name (`ghcr.io/paruff/*`), but only for Pods in the `staging` and `prod` namespaces, and Backstage runs in `fawkes` (read in this repo's manifests, not on the cluster). So an unsigned image would not be refused there. We still sign it, and check the signature with `cosign verify` before the Application points at it. Extending the policy to `fawkes` is a separate change, not decided here. Original question: a `ReplicaSet` or Deployment with the new image must pass `verify-golden-path-images` (Kyverno). Is `ghcr.io/paruff/fawkes-backstage` inside that policy's image references (`ghcr.io/paruff/*`)? The 2026-12-22 answer was yes, by pattern.
- **Q5. Open (added 2026-12-24).** How does the GitHub button check membership of `developers` or `approvers`? It probably needs the `read:org` scope and the organisation's approval of the OAuth app; not tried yet. The lighter choice is to rely on `catalog/org.yaml` alone, but someone removed from the team could then still sign in until that file changes. Settle it in task 3b.

## Acceptance criteria

1. **AC1** Opening the Backstage URL shows a Dex button and a GitHub button, and no guest login. Evidence: screenshot.
2. **AC2** A `uFawkes` developer signs in with each button, as the same Backstage user, and sees the catalog entities for `python-fawkes-path`, `java-fawkes-path`, `nodejs-fawkes-path` and the three scaffolder templates. Evidence: screenshot and `GET /api/catalog/entities` with their token returning those names.
3. **AC3** On each button, a GitHub user outside `uFawkes` is refused, and so is a member who is in neither team. Evidence: the failed attempts, logged.
4. **AC4** Anonymous `GET /api/catalog/entities` returns 401. Evidence: pasted command.
5. **AC5** A non-maintainer scaffolds a service from a template into a new repo. Evidence: the new repo and its first PipelineRun. (This is the Backstage half of AC-BETA-01.)
6. **AC6** The running image is built from a pinned upstream release, signed, pinned by digest, and `trivy image --severity HIGH,CRITICAL --ignore-unfixed` reports none. Evidence: scan output and `cosign verify` passing on the pinned digest (Q4).
7. **AC7** No secret is in git: the Dex client secret, the session secret and the GitHub OAuth app's secret come from OpenBao through External Secrets.
