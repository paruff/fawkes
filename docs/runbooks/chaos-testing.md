# Runbook: chaos testing with Chaos Mesh

How to run, watch, stop and clean up the Chaos Mesh experiments that target
`python-fawkes-path`. Written against the Chaos Mesh 2.8 docs; the cluster runs
chart `2.8.10` (`platform/apps/chaos-mesh/chaos-mesh-application.yaml`).

Chaos Mesh is an add-on. The default install leaves it out, because its images carry critical findings and it runs
a privileged pod on every node (#3117).

## Install it

Use a dev or staging cluster. The second command starts the daily pod kill in `staging`; leave it out to run
experiments only by hand.

```bash
kubectl apply -f platform/apps/chaos-mesh/chaos-mesh-application.yaml
kubectl apply -f platform/apps/chaos-mesh/chaos-mesh-experiments-application.yaml
```

## Remove it

Order matters: the controller clears the finalizers on its experiments, so the experiments must go first.

1. On a cluster whose default app lists still include Chaos Mesh, apply the current lists, or Argo CD creates the
   applications again. See what else the apply would change first:

   ```bash
   kubectl diff -k platform/bootstrap
   kubectl apply -k platform/bootstrap
   ```

2. Make sure both applications delete what they installed. Without this finalizer, the pods stay:

   ```bash
   for app in chaos-mesh-experiments chaos-mesh; do
     kubectl patch application "$app" -n argocd --type merge \
       -p '{"metadata":{"finalizers":["resources-finalizer.argocd.argoproj.io"]}}'
   done
   ```

3. Delete the experiments, and check that no `Schedule`, `PodChaos` or `NetworkChaos` is left:

   ```bash
   kubectl delete application chaos-mesh-experiments -n argocd
   kubectl delete podchaos,networkchaos --all -n chaos-mesh
   kubectl get schedules.chaos-mesh.org,podchaos,networkchaos -A
   ```

4. Delete the controller, then check for leftovers. A webhook left behind can block other changes:

   ```bash
   kubectl delete application chaos-mesh -n argocd
   kubectl get pods -n chaos-mesh
   kubectl get validatingwebhookconfigurations,mutatingwebhookconfigurations,crd -o name | grep chaos
   ```

5. Delete the empty namespace: `kubectl delete namespace chaos-mesh`.

## What exists

| Experiment | File | Kind | Effect |
| --- | --- | --- | --- |
| Pod kill | `platform/apps/chaos-mesh/experiments/python-fawkes-path-pod-kill.yaml` | `PodChaos` | Kills one `app=python-fawkes-path` pod in namespace `staging` once. |
| Network delay | `platform/apps/chaos-mesh/experiments/python-fawkes-path-network-delay.yaml` | `NetworkChaos` | Adds 300ms ± 50ms latency to one pod for 60s. |

Both objects live in namespace `chaos-mesh` and select pods in namespace `staging`.

Neither file is in an Argo CD Application or kustomization, on purpose: Argo CD
would run them as soon as they merged. Wiring them into the canary step is #1942.

The `chaos-mesh-experiments` application, where installed, runs one more: a `Schedule` in
`platform/apps/chaos-mesh/schedules/` that kills one `staging` pod every day at 06:00 UTC.

## Before you start

- Run experiments against a dev or staging cluster only, never production.
- Check that the controller is healthy:

  ```bash
  kubectl get pods -n chaos-mesh
  ```

  `chaos-controller-manager-*`, `chaos-daemon-*` (one per node) and
  `chaos-dashboard-*` should all be `Running`.
- Check that the target exists, or the experiment selects nothing:

  ```bash
  kubectl get pods -n staging -l app=python-fawkes-path
  ```

- Tell the channel the platform team uses, and note the start time. An alert or
  a failed canary during the window is probably the experiment.

## Run an experiment by hand

```bash
kubectl apply -f platform/apps/chaos-mesh/experiments/python-fawkes-path-pod-kill.yaml
# or
kubectl apply -f platform/apps/chaos-mesh/experiments/python-fawkes-path-network-delay.yaml
```

Watch what it does:

```bash
kubectl get pods -n staging -l app=python-fawkes-path -w      # pod kill: one pod terminates, a new one starts
kubectl describe podchaos python-fawkes-path-pod-kill -n chaos-mesh
kubectl describe networkchaos python-fawkes-path-network-delay -n chaos-mesh
```

The dashboard is internal only (`ClusterIP`, no Ingress):

```bash
kubectl port-forward -n chaos-mesh svc/chaos-dashboard 2333:2333
# then open http://localhost:2333
```

When you are done, delete the object. A finished experiment stays in the cluster
until you delete it, and re-applying an unchanged object does not run it again.

```bash
kubectl delete -f platform/apps/chaos-mesh/experiments/python-fawkes-path-pod-kill.yaml
kubectl delete -f platform/apps/chaos-mesh/experiments/python-fawkes-path-network-delay.yaml
```

## Read the status

`kubectl describe` shows four conditions under `Status`:

| Condition | True means |
| --- | --- |
| `Selected` | The selector matched target pods. |
| `AllInjected` | The fault is injected into every target. |
| `AllRecovered` | The fault is removed from every target. |
| `Paused` | The experiment is paused. |

Healthy runs look like this:

- **Running:** `Selected=True`, `AllInjected=True`, `AllRecovered=False`. Each
  entry under `Records` shows `Phase: Injected`.
- **Finished** (network delay after its 60s `duration`): `AllRecovered=True`,
  `AllInjected=False`. The pod's latency is back to normal.
- **Pod kill** injects once. The pod is replaced and there is nothing to recover.

## Abort an experiment mid-run

Delete it. Chaos Mesh removes the injected fault as soon as the object is deleted:

```bash
kubectl delete networkchaos python-fawkes-path-network-delay -n chaos-mesh
kubectl delete podchaos python-fawkes-path-pod-kill -n chaos-mesh
```

To stop a fault but keep the object for inspection, pause it, then resume it if needed:

```bash
kubectl annotate networkchaos python-fawkes-path-network-delay -n chaos-mesh experiment.chaos-mesh.org/pause=true
kubectl annotate networkchaos python-fawkes-path-network-delay -n chaos-mesh experiment.chaos-mesh.org/pause-
```

Pausing removes the fault. Paused time still counts toward `duration`, so after
60s the network delay stays finished even if you resume it. Pause does nothing to
`pod-kill`: the pod is already gone.

## When it goes wrong

| What you see | Meaning | What to do |
| --- | --- | --- |
| `Selected=False`, nothing happens | The selector matched no pods: `python-fawkes-path` is not running in `staging`, or its label changed. | Check `kubectl get pods -n staging -l app=python-fawkes-path`. Delete the experiment, fix the target, re-apply. |
| `AllInjected` stays `False`, `Events` shows failures | Chaos daemon could not inject the fault. | Check `kubectl logs -n chaos-mesh daemonset/chaos-daemon` and `deployment/chaos-controller-manager`. On AKS and kind the runtime must be containerd (set in the Application values). |
| `kubectl delete` hangs; `kubectl get <kind> <name> -n chaos-mesh -o yaml` shows a `deletionTimestamp` | The controller cannot remove a fault, often because the target pod no longer exists. Its finalizer blocks deletion. | Read the controller logs first. Then, only if deletion stays blocked, force-clean (below). |
| Latency stays high after the experiment is deleted | A fault was left on the pod after a forced clean. | Restart the pod: `kubectl delete pod -n staging <pod>`. The Deployment or Rollout replaces it without the fault. |
| Pod does not come back after a pod kill | Not a Chaos Mesh fault. The workload itself cannot start. | Treat it as an incident: `kubectl describe pod` and `kubectl get events -n staging`. |

Force-clean removes the finalizer without waiting for faults to be restored, so
it can leave a fault behind. Use it only when normal deletion stays blocked:

```bash
kubectl annotate networkchaos python-fawkes-path-network-delay -n chaos-mesh \
  chaos-mesh.chaos-mesh.org/cleanFinalizer=forced
```

Afterwards, check that no chaos object is left anywhere:

```bash
for r in $(kubectl api-resources | grep chaos-mesh | awk '{print $1}'); do
  kubectl get "$r" -A
done
```

## Known gaps

- The canary `AnalysisTemplate` returned "no data" in its 2026-09-17 live check,
  because Prometheus did not scrape `python-fawkes-path`. Until that is fixed, the
  analysis cannot detect an experiment's effect. See `docs/DEPLOYMENT_STRATEGY.md`.
- The one-shot experiments are applied by hand. The daily `Schedule` runs only where the add-on is installed.

## References

- Chaos Mesh docs: [Run](https://chaos-mesh.org/docs/run-a-chaos-experiment/),
  [Inspect](https://chaos-mesh.org/docs/inspect-chaos-experiments/),
  [Clean up](https://chaos-mesh.org/docs/clean-up-chaos-experiments/)
- Issues: #1939 (controller), #1940 (pod kill), #1941 (network delay), #1942
  (canary wiring), #1943 (this runbook)
