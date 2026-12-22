# Spec: Backstage sign-in through Dex, in an image we build

**Issue:** #3463 | **Epic:** #3229 | **Status:** approved by the owner on 2026-12-22 (in chat), decisions D1 to D5 as proposed. Status lives on
[Project #7](https://github.com/users/paruff/projects/7), not here.

## What was observed (2026-12-22, `fawkes-dev-aks`)

| Fact | Evidence |
| --- | --- |
| The deployed frontend offers only guest sign-in | `plugins/app/src/extensions/DefaultSignInPage.tsx` at Backstage v1.55.2 renders `<SignInPage providers={['guest']} />`; the served `module-backstage` bundle contains `providers:["guest"]` |
| The sign-in page is an extension an app can replace | the same file builds it with `SignInPageBlueprint` (`@backstage/plugin-app-react`) |
| The backend configures only GitHub sign-in, and guest is off in production | live ConfigMap `fawkes/backstage-app-config`: `auth.environment: production`, `auth.providers.github.production` with resolver `usernameMatchingUserEntityName` |
| Result: no identity, so 401 everywhere, no data leaked | pod logs show `/api/catalog/...`, `/api/permission/authorize`, `/notifications` all 401; anonymous `/api/catalog/entities` returns 401 |
| Argo CD already signs people in through its own Dex | `infra/azure-argocd/values-aks.yaml`: `dex.config` with a `github` connector, `orgs: uFawkes`, teams `developers` and `approvers` |
| Grafana signs in with GitHub directly, not Dex | ADR-043, `tests/unit/test_grafana_sso.py` |
| Catalog and templates are already configured | `catalog.locations` lists `templates/location.yaml` and the python, java and nodejs `catalog-info.yaml` files |
| The pinned image matches published advisories | #2375 (7 high); the latest upstream release is v1.58.0 |

## Decisions

| ID | Question | Answer | Why |
| --- | --- | --- | --- |
| D1 | Which identity provider? | **Dex** (owner, 2026-12-22), with the GitHub connector limited to the `uFawkes` org | The owner asked for Dex, as Argo CD does |
| D2 | Which Dex? | **Approved:** the Dex Argo CD already runs, with one added static client for Backstage. Open: see Q1 | No new component; reuses the OAuth app, the org filter and the OpenBao secret path |
| D3 | How does the login page get GitHub or Dex? | **Approved:** a custom Backstage app: our own frontend module replaces the sign-in page with an OIDC provider, and the backend adds the OIDC auth module | The default page cannot be configured; it must be replaced |
| D4 | Who may sign in? | **Approved:** members of `uFawkes` teams `developers` and `approvers`; a Backstage `User` entity must exist for them (`catalog/org.yaml`) | Matches ADR-043 and Argo CD; "no team, no access" |
| D5 | Image | **Approved:** built from a pinned upstream release (not `latest`), pushed to `ghcr.io/paruff/fawkes-backstage:<version>`, signed with cosign, pinned by digest in the Application. Also carries Python and MkDocs for TechDocs (`backstage-techdocs-image` plan) | Our own image is how #2375 and #2629 get a patched base |

## Questions and answers (2026-12-22)

- **Q1. Answered: yes.** Approved with the spec; the change still goes through a reviewed PR (`infra/` needs a second human reviewer). Checked in Argo CD's source (`util/dex/config.go`, `GenerateDexConfigYAML`): it prepends its own static clients and keeps any `staticClients` in `dex.config`, so adding one does not break Argo CD sign-in. Cluster runs Argo CD v3.6.6. Original question: may a static client for Backstage be added to Argo CD's `dex.config`? That edits Argo CD's configuration, so it needs owner approval. The alternative is a second Dex instance (more to run) or GitHub OAuth directly in Backstage (no Dex; the owner chose Dex).
- **Q2. Answered: yes, over the public URL.** `https://argocd.platform.ufawkes.dev/api/dex/.well-known/openid-configuration` returns the issuer, authorization, token, keys and userinfo endpoints with a trusted certificate. Original question: Argo CD's Dex issuer is `https://argocd.platform.ufawkes.dev/api/dex`. Can the Backstage pod reach it (public URL, or the in-cluster service), and does it need to trust the certificate?
- **Q3. Open, narrowed.** Dex advertises `email`, `preferred_username`, `name` and `groups`. Decide in task 3 by a live login which of `preferred_username` or `email` equals a `catalog/org.yaml` `User` name, and test both an allowed and an outside account. Original question: which Dex claim maps to a Backstage `User`: `preferred_username` or `email`? Check what the Dex GitHub connector emits (`useLoginAsID`, `teamNameField`) against `catalog/org.yaml`.
- **Q4. Answered by pattern, proven in task 4.** The policy's image reference is `ghcr.io/paruff/*`, which covers `ghcr.io/paruff/fawkes-backstage`; the image must be signed before the Application points at it (the same pattern stuck `beta-check` on 2026-12-22). Original question: a `ReplicaSet` or Deployment with the new image must pass `verify-golden-path-images` (Kyverno). Is `ghcr.io/paruff/fawkes-backstage` inside that policy's image references (`ghcr.io/paruff/*`)? Yes by pattern; the image must be signed before the Application points at it.

## Acceptance criteria

1. **AC1** Opening the Backstage URL shows a Dex/GitHub sign-in, not a guest login. Evidence: screenshot.
2. **AC2** A `uFawkes` developer signs in and sees the catalog entities for `python-fawkes-path`, `java-fawkes-path`, `nodejs-fawkes-path` and the three scaffolder templates. Evidence: screenshot and `GET /api/catalog/entities` with their token returning those names.
3. **AC3** A GitHub user outside `uFawkes` is refused. Evidence: the failed attempt, logged.
4. **AC4** Anonymous `GET /api/catalog/entities` returns 401. Evidence: pasted command.
5. **AC5** A non-maintainer scaffolds a service from a template into a new repo. Evidence: the new repo and its first PipelineRun. (This is the Backstage half of AC-BETA-01.)
6. **AC6** The running image is built from a pinned upstream release, signed, pinned by digest, and `trivy image --severity HIGH,CRITICAL --ignore-unfixed` reports none. Evidence: scan output and the Kyverno admission passing.
7. **AC7** No secret is in git: the OIDC client secret comes from OpenBao through External Secrets.
