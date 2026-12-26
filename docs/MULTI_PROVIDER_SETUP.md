# Multi-Provider Git and Container Registry Setup

The golden-path Tekton pipeline (`platform/apps/tekton/golden-path-pipeline.yaml`)
is provider-agnostic by design: it takes a plain git clone URL (`repo-url`) and
a plain image reference (`image-name`), and authenticates to whichever registry
that image reference points at via a generic `dockerconfig` Secret. Nothing
provider-specific is hardcoded in the pipeline itself - what differs per
provider is only (a) the URL/reference format and (b) how you generate the
credential that goes into that Secret. This doc is the reference for both,
per provider.

## GitHub webhook on a new cluster

The credentials in this document are not committed. On each cluster:

1. `ignite.sh` runs `./scripts/store-secrets.sh`, which stores `github-webhook-secret`
   in OpenBao; External Secrets creates the Secret. Read the key with
   `kubectl -n fawkes get secret github-webhook-secret -o jsonpath='{.data.secretToken}' | base64 -d`.
2. Put the values only a person can supply into OpenBao with
   `scripts/put-secret.sh`; External Secrets creates each Secret within the
   hour. `=-` reads the value from stdin, so it stays out of shell history.
   They live in the cluster's OpenBao, so a rebuilt cluster needs them again.

   ```bash
   # SonarCloud token
   ./scripts/put-secret.sh fawkes sonarqube-scan-token token=-
   # Fine-grained PAT: contents and pull requests write on the GitOps repo,
   # deployments write on the app repo
   ./scripts/put-secret.sh fawkes tekton-gitops-github-token token=-
   # GitHub token that dora-metrics reads deployments with
   ./scripts/put-secret.sh fawkes dora-metrics-github-token token=-
   # Catalog-read token the devex verification plane sends to Backstage; any random value:
   #   openssl rand -hex 32 | ./scripts/put-secret.sh fawkes backstage-plane-token token=-
   # Scaffolder-only token the verifier runs a template with (#2354); any random value:
   #   openssl rand -hex 32 | ./scripts/put-secret.sh fawkes backstage-scaffolder-token token=-
   # GitHub token Backstage creates repos with (#2354): a fine-grained PAT for the owner, with
   # Administration and Contents write (and Metadata read) on the repositories it may create:
   #   ./scripts/put-secret.sh fawkes backstage-github-credentials token=-
   # Slack incoming webhook URL that Alertmanager posts alerts to
   ./scripts/put-secret.sh monitoring alertmanager-slack-webhook slack-webhook-url=-
   # Postgres backups (#3486): the platform backup storage account's key, then this cluster's
   # ObjectStore, pointing at its own container (aks or k3s-lan). With az signed in:
   #   ./scripts/create-backup-store.sh <storage account> aks
   # It stores the key the same way as:
   #   ./scripts/put-secret.sh fawkes db-shared-backups AZURE_STORAGE_ACCOUNT=<storage account> AZURE_STORAGE_KEY=-
   # GitHub OAuth app (owned by the uFawkes org) that signs people in to Argo CD (#2190). The client
   # ID is not secret; the client secret is read from stdin. Callback URL:
   # https://argocd.platform.ufawkes.dev/api/dex/callback
   #   ./scripts/put-secret.sh argocd argocd-github-oauth clientID=<client-id> clientSecret=-
   # GitHub OAuth apps that sign people in to Grafana and Backstage (ADR-043, #2190); same shape.
   #   ./scripts/put-secret.sh monitoring grafana-github-oauth clientID=<client-id> clientSecret=-
   #   ./scripts/put-secret.sh fawkes backstage-github-oauth clientID=<client-id> clientSecret=-
   ```

   To see which GitHub token a Secret holds, without printing it, run `scripts/token-whoami.sh`:

   ```bash
   ./scripts/on-cluster.sh aks -- ./scripts/token-whoami.sh fawkes tekton-gitops-github-token uFawkes/fawkes
   ```

   It prints the key name, token prefix, expiry, scopes and the HTTP status of `GET /user` and of each
   repo's pulls. Match the expiry, and GitHub's "last used" mark, to your token list. A fine-grained PAT
   reports no scopes. It does not read tokens inside a `.dockerconfigjson` (the `ghcr-*` Secrets).

   Also `ghcr-push-creds` (see "GitHub Container Registry" below) and
   `cosign-signing-key` (see "Image signing key" below).

   This cluster's `letsencrypt-prod` ClusterIssuer is made here, not in git (#2629): the ACME
   issuer on AKS, and on k3s-lan a local CA under the same name, because Let's Encrypt can't
   reach the LAN. Run it once `letsencrypt-prod` has left git, and again on a rebuilt cluster:

   ```bash
   ./scripts/create-cluster-issuer.sh aks       # or k3s-lan; --print shows what it applies
   ```

   **Never delete Secret `openbao/openbao-unseal-key` or the `data-openbao-0`
   volume.** The key decrypts OpenBao's storage: without it every stored
   password and token is lost, and nothing else holds a copy (backups: #2467).
   `bootstrap-secrets.sh` creates the key once and never replaces it.
3. Add a webhook on `paruff/python-fawkes-path`: URL
   `http://<ingress IP>/tekton-webhook`, content type `application/json`, push
   events only, secret from:

   ```bash
   kubectl -n fawkes get secret github-webhook-secret -o jsonpath='{.data.secretToken}' | base64 -d
   ```

The Ingress accepts only GitHub's webhook addresses, so a `curl` from elsewhere
gets 403. If GitHub's own deliveries get 403, compare `gh api meta --jq .hooks`
with `whitelist-source-range` in
`platform/apps/tekton/eventlistener-github-skeleton.yaml`. This needs the ingress
controller to see the real client address: nothing may proxy in front of it.

Only the current tip of `main` is promoted. A redelivered older push, or a
manual run of an older revision, builds and reports success but does not deploy.
If the tip fails, nothing older deploys in its place. To roll back, revert in the
GitOps repo.

### Image signing key

The pipeline signs each image and attaches a CycloneDX SBOM with the Secret
`cosign-signing-key`. **Without it the run fails and nothing is deployed.** On
each cluster, with `cosign` run from its image (the directory must be under
`$HOME` so Docker can mount it):

```bash
d=$(mktemp -d "$HOME/cosign.XXXXXX")
P=$(openssl rand -hex 24)   # stored in the Secret; nobody needs to type it
docker run --rm --user 0 -v "$d:/w" -w /w -e COSIGN_PASSWORD="$P" \
  ghcr.io/sigstore/cosign/cosign:v3.1.6 generate-key-pair
printf '%s' "$P" | ./scripts/put-secret.sh fawkes cosign-signing-key \
  cosign.key=@"$d/cosign.key" cosign.pub=@"$d/cosign.pub" cosign.password=-
rm -rf "$d"; unset P
```

Signatures are not written to the public transparency log. To verify an image:

```bash
kubectl -n fawkes get secret cosign-signing-key -o jsonpath='{.data.cosign\.pub}' | base64 -d > cosign.pub
docker run --rm -v "$PWD:/w" -w /w ghcr.io/sigstore/cosign/cosign:v3.1.6 \
  verify --key cosign.pub --insecure-ignore-tlog=true ghcr.io/paruff/python-fawkes-path:<tag>
```

## How the pipeline consumes these

```yaml
# PipelineRun params
params:
  - name: repo-url
    value: <see "Git source" below for your provider>
  - name: image-name
    value: <see "Container registry" below for your provider>

# PipelineRun workspaces - dockerconfig is optional; omit it entirely for a
# public repo/registry that needs no auth.
workspaces:
  - name: source
    volumeClaimTemplate:
      spec:
        accessModes: ["ReadWriteOnce"]
        resources:
          requests:
            storage: 2Gi
  - name: dockerconfig
    secret:
      secretName: <registry-creds-secret-name>
      items:
        - key: .dockerconfigjson
          path: config.json
```

Every registry section below ends in the same `kubectl create secret docker-registry`
command shape - only `--docker-server`, `--docker-username`, and `--docker-password`
change.

---

## Git source providers

| Provider | `repo-url` format | Auth needed for a private repo |
|---|---|---|
| GitHub | `https://github.com/<org>/<repo>.git` | `https://x-access-token:<PAT>@github.com/<org>/<repo>.git` |
| GitLab | `https://gitlab.com/<group>/<repo>.git` | `https://oauth2:<PAT>@gitlab.com/<group>/<repo>.git` |
| Bitbucket | `https://bitbucket.org/<workspace>/<repo>.git` | `https://x-token-auth:<app-password>@bitbucket.org/<workspace>/<repo>.git` |
| AWS CodeCommit | `https://git-codecommit.<region>.amazonaws.com/v1/repos/<repo>` | IAM Git credentials (generated in IAM console) embedded the same way, or `git-remote-codecommit` (needs the AWS CLI baked into `fetch-source`'s image - not there by default) |
| Azure Repos | `https://dev.azure.com/<org>/<project>/_git/<repo>` | `https://<any-string>:<PAT>@dev.azure.com/<org>/<project>/_git/<repo>` |
| Google Cloud Source Repositories | `https://source.developers.google.com/p/<project>/r/<repo>` | Needs a Google credential helper in the clone image - simplest path is mirroring to GitHub/GitLab instead, or baking `gcloud`/the Cloud Source Repos credential helper into a custom `fetch-source` image |
| Local/native git (self-hosted, e.g. `git-daemon`/Gitea/self-hosted GitLab) | `https://git.internal.example/<org>/<repo>.git` (or `git://` for anonymous read) | Same embedded-credential pattern as GitHub, or an SSH deploy key (see below) |

For all HTTPS-with-embedded-token forms above, the token goes directly in
`repo-url` - fine for a `PipelineRun` param (not logged in plaintext by
Tekton, but visible to anyone who can `kubectl get pipelinerun -o yaml`).
For anything more sensitive, mount the token as a workspace/Secret and have
`fetch-source`'s script read it into the clone URL at runtime instead of
passing it as a literal param - the current `fetch-source` task
(`platform/apps/tekton/golden-path-pipeline.yaml`) would need a small change
to do that; it currently clones with the URL as given.

### SSH instead of HTTPS (any provider, including local native git)

Add an `ssh-creds` workspace backed by a `kubernetes.io/ssh-auth` Secret,
mount it at `fetch-source`'s `$HOME/.ssh`, and use an `ssh://` or
`git@host:org/repo.git` form for `repo-url`:

```bash
kubectl create secret generic git-ssh-creds \
  --type=kubernetes.io/ssh-auth \
  --from-file=ssh-privatekey=/path/to/deploy_key \
  -n fawkes
```

---

## Container registries

### GitHub Container Registry (GHCR) - reference implementation, already wired up

```bash
# Reads the classic PAT (write:packages) from stdin; the username is not secret.
read -rs PAT && jq -n --arg u <github-username> --arg p "$PAT" \
  '{auths: {"ghcr.io": {username: $u, password: $p, auth: ("\($u):\($p)" | @base64)}}}' \
  | ./scripts/put-secret.sh fawkes ghcr-push-creds .dockerconfigjson=-; unset PAT
```
`image-name`: `ghcr.io/<owner>/<repo>`

Kyverno reads the same private packages to check signatures (#3058), with its own token: a classic PAT with `read:packages` only, not the push token.

```bash
read -rs PAT && jq -n --arg u <github-username> --arg p "$PAT" \
  '{auths: {"ghcr.io": {username: $u, password: $p, auth: ("\($u):\($p)" | @base64)}}}' \
  | ./scripts/put-secret.sh kyverno ghcr-pull-creds .dockerconfigjson=-; unset PAT
```

Staging and prod pull the same private packages with a `ghcr-pull` Secret each (#2601), and `fawkes` pulls the
Backstage image with its own (#3463). Use a classic PAT with `read:packages` only; one token for all three is fine,
since it can only read.

```bash
read -rs PAT && CFG="$(jq -n --arg u <github-username> --arg p "$PAT" \
  '{auths: {"ghcr.io": {username: $u, password: $p, auth: ("\($u):\($p)" | @base64)}}}')"; unset PAT
printf '%s' "$CFG" | ./scripts/put-secret.sh staging ghcr-pull .dockerconfigjson=-
printf '%s' "$CFG" | ./scripts/put-secret.sh prod ghcr-pull .dockerconfigjson=-
printf '%s' "$CFG" | ./scripts/put-secret.sh fawkes ghcr-pull .dockerconfigjson=-; unset CFG
```

### GitLab Container Registry

```bash
kubectl create secret docker-registry gitlab-registry-creds \
  --docker-server=registry.gitlab.com \
  --docker-username=<gitlab-username-or-deploy-token-name> \
  --docker-password=<personal access token or deploy token, scope: write_registry> \
  -n fawkes
```
`image-name`: `registry.gitlab.com/<group>/<project>`

### Bitbucket (via a linked registry - Bitbucket itself doesn't host images)

Bitbucket has no first-party container registry; pair it with any registry
below (commonly Docker Hub or ECR) and use Bitbucket only as the git source.

### AWS ECR

ECR auth tokens expire after 12 hours, so this secret needs periodic
regeneration (a CronJob, or re-run before each pipeline batch) rather than
being a one-time setup step like the others:

```bash
aws ecr get-login-password --region <region> | \
kubectl create secret docker-registry ecr-push-creds \
  --docker-server=<account-id>.dkr.ecr.<region>.amazonaws.com \
  --docker-username=AWS \
  --docker-password-stdin \
  -n fawkes
```
`image-name`: `<account-id>.dkr.ecr.<region>.amazonaws.com/<repo>`

(Longer-term: an IRSA-bound ServiceAccount + kaniko's ECR credential helper
avoids the 12-hour rotation entirely - out of scope for this doc, flagging
as the better long-term path if AWS becomes a primary registry rather than
an example.)

### Azure Container Registry (ACR)

```bash
kubectl create secret docker-registry acr-push-creds \
  --docker-server=<registry-name>.azurecr.io \
  --docker-username=<service-principal-app-id> \
  --docker-password=<service-principal-password> \
  -n fawkes
```
`image-name`: `<registry-name>.azurecr.io/<repo>`

(Service principal needs `AcrPush` role on the registry: `az role assignment
create --assignee <app-id> --scope <acr-resource-id> --role AcrPush`.)

### Google Artifact Registry (GCR's successor - GCR itself is deprecated)

```bash
kubectl create secret docker-registry gar-push-creds \
  --docker-server=<region>-docker.pkg.dev \
  --docker-username=_json_key \
  --docker-password="$(cat service-account-key.json)" \
  -n fawkes
```
`image-name`: `<region>-docker.pkg.dev/<project>/<repository>/<image>`

(The service account needs the `roles/artifactregistry.writer` role.)

### Harbor (self-hosted)

```bash
kubectl create secret docker-registry harbor-push-creds \
  --docker-server=harbor.127.0.0.1.nip.io \
  --docker-username=<harbor-user> \
  --docker-password=<harbor-user-password-or-robot-account-token> \
  -n fawkes
```
`image-name`: `harbor.127.0.0.1.nip.io/<project>/<repo>`

Harbor's robot accounts (Project → Robot Accounts) are the better fit for a
pipeline than a real user's password - scoped to push-only on one project,
revocable independently.

### Local/native registry (e.g. a bare `registry:2` container, no auth)

```yaml
# No dockerconfig workspace needed at all - omit it from the PipelineRun.
image-name: <registry-host>:5000/<repo>
```
kaniko's `--insecure`/`--skip-tls-verify` flags (added to `build-and-push`'s
`args` in the pipeline) are needed if this registry has no valid TLS cert -
not on by default, since every other provider above uses real TLS.

---

## Adding a new provider not listed here

Nothing in the pipeline needs to change for a provider that fits the
`https://<host>/<path>.git` + `docker-registry` Secret pattern above - only
this doc needs a new row/section. A provider needing a genuinely different
auth mechanism (a cloud SDK credential helper, a custom clone protocol) would
need a change to `fetch-source`'s or `build-and-push`'s step image/script in
`platform/apps/tekton/golden-path-pipeline.yaml`.
