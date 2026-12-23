---
name: tekton-pipeline-debug
description: "Debug Tekton PipelineRuns, TaskRuns and Pipelines: parameter substitution, workspace binding, task order and failure analysis"
when_to_use:
- a PipelineRun is stuck in Pending or Running
- a TaskRun fails with unclear logs
- a parameter, workspace or PVC binding does not resolve
- a scaffolded golden-path service's pipeline fails
when_not_to_use:
- building or changing GitHub reusable workflows (use reusable-workflow-builder)
- reviewing the Argo CD Application that deploys the result (use argocd-app-review)
inputs:
  pipelinerun:
    type: string
    description: PipelineRun name, or the latest failed run
  namespace:
    type: string
    description: namespace of the run
outputs:
  debug_report:
    type: markdown
    description: run status, failed TaskRuns, root cause, parameter trace and a fix
escalation: If the run cannot be read through the Tekton or Kubernetes tools, say which read failed and stop instead of guessing the cause from the spec alone
---

# Skill: tekton-pipeline-debug

## Purpose

Debug Tekton PipelineRuns, TaskRuns, and Pipeline resources. Resolve parameter substitution, workspace binding, task execution order, and failure analysis.

## When to Use

- PipelineRun stuck in Pending/Running
- TaskRun failures with unclear logs
- Parameter resolution issues
- Workspace/PVC binding problems
- Debugging golden-path pipeline templates

## Process

1. Identify the failing run and read it through the "MCP Tools Used", as the numbered "Workflow" says.
2. Work through the prompt template's checks, and for scaffolded services match the first red task in "Scaffolded-service failures".
3. Report the root cause and fix in the "Output Format".

## Capabilities

1. **PipelineRun Analysis** — Status, conditions, task run map, retries
2. **TaskRun Deep Dive** — Step logs, termination reasons, exit codes, timing
3. **Parameter Resolution** — Trace `$(params.xxx)`, `$(tasks.xxx)`, `$(context.xxx)` substitution
4. **Workspace Debugging** — PVC binding, volume mounts, emptyDir vs PVC
5. **Resource Quota/Limits** — Check if Pod scheduling fails due to resources
6. **Pipeline/Task Spec Validation** — Required params, results, workspaces declared

## MCP Tools Used

- `tekton-mcp-server`: `list_pipelineruns`, `get_pipelinerun`, `list_taskruns`, `get_taskrun`, `list_pipelines`, `get_pipeline`, `list_tasks`, `get_task`
- `kubernetes` (via mcp-server-kubernetes): Pod logs, events, PVC status

## Prompt Template

```
You are a Tekton pipeline debugger. Analyze the failing PipelineRun/TaskRun:

### PipelineRun Analysis
- Name: <pipelinerun-name>
- Namespace: <namespace>
- Status: <Pending|Running|Succeeded|Failed>
- Conditions: <Succeeded, Failed, Running, ...>
- TaskRun map: <taskName -> TaskRun status>

### Failure Investigation
For each failed TaskRun:
1. Get TaskRun details (steps, termination, timing)
2. Check step logs for error messages
3. Verify parameter values were resolved correctly
4. Check workspace PVC binding status
5. Check Pod events (OOMKilled, Evicted, ImagePullBackOff)

### Parameter Resolution Trace
- List all Pipeline params + values
- List all Task params + values (after substitution)
- Check `$(params.xxx)`, `$(tasks.xxx.results.yyy)`, `$(context.pipelineRun.namespace)`

### Common Failure Patterns
- [ ] ImagePullBackOff: wrong image, missing credentials
- [ ] OOMKilled: memory limit too low
- [ ] CreateContainerConfigError: missing secret/configmap
- [ ] PVC Pending: storage class, capacity, access mode
- [ ] Parameter not resolved: typo in param name, missing default
- [ ] Task timeout: `timeout` field exceeded
- [ ] Step script failure: non-zero exit, `set -e` issues

### Golden-Path Specific (platform/apps/tekton/golden-path-pipeline.yaml)
- [ ] Pipeline name matches `<service>-pipeline`
- [ ] Tasks: fetch-source, build, test, containerize, sign, deploy
- [ ] Workspaces: source, cache, dockerconfig, kubeconfig
- [ ] Params: git-repo, git-revision, image-url, deploy-namespace
```

## Workflow

1. Identify failing PipelineRun (name, namespace)
2. Use `tekton-mcp-server` to get full PipelineRun + TaskRun details
3. For failed TaskRuns, get step-by-step logs
4. Cross-reference with Pod events via Kubernetes MCP
5. Trace parameter resolution from Pipeline → Task → Step
6. Report root cause with fix

## Output Format

```
## Tekton Debug: <pipelinerun-name>

### PipelineRun Status
- Phase: <status>
- Start: <time> | End: <time> | Duration: <X>

### Failed TaskRuns
| TaskRun | Task | Status | Duration | Exit Code |
|---------|------|--------|----------|-----------|
| ... | ... | Failed | 2m30s | 1 |

### Root Cause
**TaskRun**: <name>
**Step**: <step-name>
**Error**: <error message from logs>
**Likely Cause**: <parameter typo / OOM / image pull / PVC>

### Parameter Resolution
```yaml
# Pipeline params
params:
  - name: git-revision
    value: "abc123"  # ✓ resolved
  - name: image-tag
    value: ""        # ✗ empty, no default

# Task params after substitution
```

### Fix

```yaml
# patch for PipelineRun or Pipeline spec
```
```

## Example Usage
```
/tekton-pipeline-debug my-app-pipelinerun-xyz --namespace fawkes
/tekton-pipeline-debug --latest-failed --namespace fawkes
/tekton-pipeline-debug --pipeline my-app-pipeline --namespace fawkes
```

## Scaffolded-service failures (#2354)

A service scaffolded from Backstage (`*-fawkes-path` repo) fails in a fixed order. Find the first red
task with `scripts/watch-pipelinerun.sh <run> --context <ctx>`, then match it here.

| First failing step | Log line | Cause | Fix |
| --- | --- | --- | --- |
| No PipelineRun at all | listener returns 202 | repo name does not match the trigger (`paruff/<name>-fawkes-path`) or push was not to `main` | rename; check the CEL filter in `eventlistener-github-skeleton.yaml` |
| `fetch-source` | `could not read Username for 'https://github.com'` | repo is private; the clone is anonymous | make the repo public (template sets `repoVisibility: public`) |
| `lint-and-test` | `ruff check` / `ruff format --check` | skeleton not clean under the pipeline's ruff (0.17.6, no config) | fix the skeleton; `tests/unit/test_python_skeleton_lint.py` catches it |
| `build-and-push` | `EXPOSE requires at least one argument` | `port` empty: API scaffolds skip form defaults | template uses `parameters.port \| default(8000)` |
| `scan-image` | `UNAUTHORIZED` from `ghcr.io/token` | new ghcr package is private; the image label does not link it | set the package public in the GitHub UI (no API) |
| `gitops-promote` | `Write access to repository not granted` (403) | the PAT in `tekton-gitops-github-token` cannot see `<repo>-gitops` | add the repo to the token's repository access |
| ArgoCD never syncs | no Application | no `platform/apps/golden-paths/<name>/config.yaml` | PR the config; see `docs/runbooks/scaffold-a-service-by-hand.md` |

Tests that only read YAML pass while all of these fail live. Reproduce the real environment: render the
skeleton and run the pipeline's own commands on a copy outside the repo.
