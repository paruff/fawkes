# Skill: tekton-pipeline-debug

## Purpose

Debug Tekton PipelineRuns, TaskRuns, and Pipeline resources. Resolve parameter substitution, workspace binding, task execution order, and failure analysis.

## When to Use

- PipelineRun stuck in Pending/Running
- TaskRun failures with unclear logs
- Parameter resolution issues
- Workspace/PVC binding problems
- Debugging golden-path pipeline templates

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
