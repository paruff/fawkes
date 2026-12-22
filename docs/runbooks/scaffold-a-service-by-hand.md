# Scaffold a service and take it to staging, by hand

The Python template now creates the gitops repo and opens the onboarding PR itself (#2599), so
steps 2 and 3 below only need checking. Registering the catalog entry (step 1) and the pipeline's
access (step 4) are still by hand. Learned from #2354; verified live on `fawkes-dev-aks`.

Replace `<name>` with the service name; the repo must be `paruff/<name>-fawkes-path`.

## 1. Scaffold

Backstage → Create → Python Microservice. Repo `paruff/<name>-fawkes-path`, public. The task ends
`failed` at `catalog:register` (restricted static token, until sign-in #2190). Repo, push webhook and
skeleton are already created. Register the entry yourself:

```bash
# token stays in the shell; never echo it
TOKEN=$(kubectl --context <ctx> -n fawkes get secret backstage-scaffolder-token -o jsonpath='{.data.token}' | base64 -d)
kubectl --context <ctx> -n fawkes port-forward svc/backstage 7007:7007 &
curl -sS -X POST localhost:7007/api/catalog/locations -H "Authorization: Bearer $TOKEN" \
  -H 'Content-Type: application/json' \
  -d '{"type":"url","target":"https://github.com/paruff/<name>-fawkes-path/blob/main/catalog-info.yaml"}'
```

API scaffolds skip form defaults; send `port` (8000) explicitly if you do not use the form.

## 2. Check the gitops repo (automatic)

The template publishes `paruff/<name>-fawkes-path-gitops` (public, because Argo CD has no repository
credentials) from `templates/python-service/gitops-skeleton/`: a canary Rollout with its Services,
ServiceAccount, ServiceMonitor and AnalysisTemplates, and `overlays/beta` and `overlays/prod`.
Check that the repo exists. For a service scaffolded before #2599, create it by hand: copy
`paruff/python-fawkes-path-gitops`, replace `python-fawkes-path` with `<name>-fawkes-path` throughout
(the image name must match `deployment.yaml`), and push it.

## 3. Review and merge the onboarding PR (automatic PR, manual merge)

The template opens a PR on `paruff/fawkes`, branch `golden-path/<name>-fawkes-path`, adding
`platform/apps/golden-paths/<name>-fawkes-path/config.yaml`. A person reviews and merges it; the
`golden-paths` ApplicationSet then generates the Application. For a service scaffolded
before #2599, add the file by hand (copy the python one; `name`,
`repoURL: https://github.com/paruff/<name>-fawkes-path-gitops.git`, `targetRevision: main`).

## 4. Let the pipeline reach the repos

- Add `<name>-fawkes-path-gitops` to the repository access of the fine-grained token stored in
  `tekton-gitops-github-token` (Contents and Pull requests write; the promote step merges the staging bump normally, without `--admin`, and only opens the production PR).
- Set the ghcr package `<name>-fawkes-path` public (Package settings → Danger zone). There is no API for this,
  and the `org.opencontainers.image.source` label does not do it for personal-token pushes.

Check all of it before the first run: `scripts/golden-path-preflight.sh paruff/<name>-fawkes-path paruff/<name>-fawkes-path-gitops` (exit 0 = every grant in place).

## 5. Run and verify

```bash
scripts/watch-pipelinerun.sh <run-name> --context <ctx>    # run with run_in_background
kubectl --context <ctx> -n argocd get app <name>-fawkes-path
scripts/validate-golden-path-devportal.sh --repo paruff/<name>-fawkes-path
```

A failed task is explained in the `tekton-pipeline-debug` skill (scaffolded-service failures table).
