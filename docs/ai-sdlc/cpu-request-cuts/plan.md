# Plan: lower idle CPU requests to clear KubeCPUOvercommit

Found in the alert channel on 2026-12-19. `KubeCPUOvercommit` reports that pod CPU requests exceed what fawkes-dev-aks
can hold after losing a node, by 1.45 CPU on 2026-12-12 and 2.40 CPU on 2026-12-19. The owner approved drafting the
cuts on 2026-12-19.

The owner's `kubectl` read on 2026-12-19 (one moment, Saturday night) showed the largest requests far above use:
Backstage 2 x 500m, Weaviate 500m, text2vec-transformers 500m (none in the top 15 by use, so under 4m each), and
`db-shared-dev` 500m (10m used).

Change: requests only. Backstage 500m -> 150m per pod, Weaviate 500m -> 100m, text2vec-transformers 500m -> 150m,
`db-shared-dev` 500m -> 250m. Limits stay, so bursts and start-up are unaffected. That frees 1.7 CPU, which on its
own does not clear the 2.40 CPU gap; smart-alerting, Loki and Tempo (about 0.4 CPU more) and the Backstage replica
count are separate decisions.

## Order of operations

`platform/apps/` is synced by Argo CD. No ApplicationSet in this repo was found to include `extensions/ai/`, so after
merge the Weaviate change may need the Weaviate Application re-applied the way it was first created; check its
requests on the cluster.

## Verification Strategy

- `tests/unit/test_cpu_request_cuts.py` (4 tests): red on main, green on this branch.
- After sync: `kubectl get pods -A -o json` shows the new requests, the four workloads stay Ready, and
  `KubeCPUOvercommit` reports a smaller gap in the alert channel.

## Second round (2026-12-20)

`KubeCPUOvercommit` rose to 3.04 CPU on 2026-12-20 (alert at 01:48Z), so #3295's 1.7 CPU leaves about 1.3 CPU. The
owner chose both more cuts and a fourth node on 2026-12-20. This round lowers requests only: smart-alerting
200m -> 100m per pod (2 pods), Loki 250m -> 100m, Tempo 150m -> 100m, freeing 0.4 CPU. The node is a separate PR
under `infra/azure/`.

Verification: `tests/unit/test_cpu_request_cuts.py` covers the three new cases (3 red on main, 7 green here); after
sync the three workloads stay Ready and `KubeCPUOvercommit` reports a smaller gap.
