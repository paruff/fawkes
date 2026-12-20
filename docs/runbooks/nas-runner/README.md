# Self-hosted runner on the Synology NAS

[ADR-041](../../adr/ADR-041-lan-k3s-cluster.md). The `golden-path-verification` workflow runs on
this runner because GitHub-hosted runners cannot reach the AKS API (it allows only the home
address `94.63.241.121/32`). Checked on 2026-12-01: the NAS reaches the internet as that same
address, so no Azure change is needed.

**Run these yourself.** The registration token never goes through an assistant.

## Safety first: the repository is public

A self-hosted runner runs whatever a workflow tells it to. Before you start it:

1. Settings → Actions → General → "Fork pull request workflows": **Require approval for all
   outside collaborators**.
2. Workflows on the `fawkes-lan` label start only from `schedule`, `workflow_dispatch`, a `push` to
   `main`, or a `workflow_run` of a `main`-only workflow; `tests/unit/test_nas_runner.py` finds every
   such workflow and enforces this. Never add `pull_request`, `pull_request_target`, `issue_comment`
   or another fork-triggerable event to one. This check stops a maintainer or agent from adding one;
   it cannot stop a fork PR that adds its own workflow, which is what the approval setting in step 1 is for.
3. The container has no Docker socket, is not privileged, and is limited to 2 GB.

## Start it

On this machine:

```bash
gh api -X POST repos/paruff/fawkes/actions/runners/registration-token --jq .token   # valid 1 hour
scp -r docs/runbooks/nas-runner nas:~/nas-runner
```

On the NAS (Docker is `/usr/local/bin/docker`; your user is in the `docker` group):

```bash
cd ~/nas-runner
RUNNER_TOKEN=<token> /usr/local/bin/docker compose up -d --build
/usr/local/bin/docker compose logs --tail=20 runner      # expect "Listening for Jobs"
```

Then recreate it without the token, so it is not kept in the container's environment:

```bash
/usr/local/bin/docker compose up -d --force-recreate     # credentials live in the runner-home volume
```

## Check it

```bash
gh api repos/paruff/fawkes/actions/runners --jq '.runners[] | {name, status, labels: [.labels[].name]}'
gh workflow run golden-path-verification.yml --repo paruff/fawkes
```

The runner should show `online` with labels `self-hosted` and `fawkes-lan`. The workflow reads the
kubeconfig from the `GOLDEN_PATH_KUBECONFIG` secret, so nothing sensitive is kept on the NAS besides
the runner's own credentials.

## Stop or replace it

```bash
/usr/local/bin/docker compose down            # keeps the volume (and the registration)
/usr/local/bin/docker compose down -v         # forgets it; also remove it under Settings → Actions → Runners
```

Everything a job needs is baked into the image (kubectl, az, gh, jq, make, pytest, PyYAML); workflows install
nothing per run. After changing the `Dockerfile`, rebuild and recreate without a token (the registration
lives in the `runner-home` volume):

```bash
cd ~/nas-runner && /usr/local/bin/docker compose up -d --build
```

Update the image by bumping the pinned versions in `Dockerfile` and `compose.yml` together.
