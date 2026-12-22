# Evidence: CPU and memory requests against measured use (#3508)

Collected 2026-12-22 from the dev Prometheus on `fawkes-dev-aks`, with
`python3 scripts/resource-evidence.py --url http://localhost:9090 --days 3`.

**Read this first**

- The window is **3 days, not the 7 the issue asks for.** Prometheus could not serve 7-day queries (503 and
  deadline errors). This table is a first pass; do not apply any request from it until it is redone over 7 days.
- Not checked: whether a `golden-path-verification` run or a Tekton build fell inside the window. Both are needed.
- Suggestions are 1.3 x p95 CPU and 1.2 x p95 memory, never below the observed max. They are for a person to
  approve, not values to apply. A suggestion above the request means the request is too low.
- `fawkes/weaviate` still requests 500m, although #3295 lowered it to 100m: the change has not reached the cluster.
- Kube-system, kyverno and OpenBao rows need a human decision before any change (see #3508).

Window: last 3 days. Rows are sorted by CPU request minus suggested request, largest first.

| Namespace | Workload | Container | CPU req | CPU p95 | CPU max | CPU suggested | Mem req | Mem p95 | Mem max | Mem suggested | Throttled |
|---|---|---|---|---|---|---|---|---|---|---|---|
| fawkes | weaviate | weaviate | 500m | 1m | 2m | 10m | 1024Mi | 53Mi | 53Mi | 64Mi | 0% |
| fawkes | transformers-inference | transformers-inference | 500m | 2m | 16m | 20m | 1024Mi | 477Mi | 477Mi | 576Mi | 0% |
| fawkes | db-shared-dev | postgres | 250m | 18m | 28m | 30m | 1024Mi | 260Mi | 337Mi | 344Mi | 0% |
| kube-system | metrics-server | metrics-server | 153m | 3m | 3m | 10m | 120Mi | 76Mi | 77Mi | 96Mi | 1% |
| monitoring | prometheus-stack-grafana | grafana | 150m | 9m | 15m | 20m | 384Mi | 375Mi | 395Mi | 456Mi | 0% |
| fawkes | backstage | backstage-backend | 150m | 13m | 25m | 30m | 512Mi | 293Mi | 376Mi | 376Mi | 1% |
| chaos-mesh | chaos-dns-server | chaos-dns-server | 100m | 1m | 1m | 10m | 70Mi | 42Mi | 43Mi | 56Mi | 0% |
| fawkes | smart-alerting | smart-alerting | 100m | 3m | 3m | 10m | 256Mi | 45Mi | 46Mi | 56Mi | 1% |
| fawkes | space-metrics | space-metrics | 100m | 4m | 5m | 10m | 128Mi | 68Mi | 69Mi | 88Mi | 0% |
| fawkes | tekton-pipelines-webhook | webhook | 100m | 1m | 2m | 10m | 100Mi | 148Mi | 162Mi | 184Mi | 0% |
| ingress-nginx | ingress-nginx-controller | controller | 100m | 2m | 4m | 10m | 90Mi | 84Mi | 99Mi | 104Mi | 0% |
| kube-system | azure-wi-webhook-controller-manager | manager | 100m | 2m | 2m | 10m | 20Mi | 34Mi | 34Mi | 48Mi | 0% |
| kube-system | coredns | coredns | 100m | 2m | 3m | 10m | 70Mi | 42Mi | 43Mi | 56Mi | 0% |
| kube-system | kube-proxy | kube-proxy | 100m | 3m | 8m | 10m | 0Mi | 51Mi | 54Mi | 64Mi | 0% |
| kyverno | kyverno-background-controller | controller | 100m | 2m | 2m | 10m | 64Mi | 68Mi | 68Mi | 88Mi | 0% |
| kyverno | kyverno-cleanup-controller | controller | 100m | 2m | 3m | 10m | 64Mi | 27Mi | 29Mi | 40Mi | 0% |
| kyverno | kyverno-reports-controller | controller | 100m | 5m | 8m | 10m | 64Mi | 51Mi | 62Mi | 64Mi | 0% |
| logging | loki | loki | 100m | 6m | 8m | 10m | 512Mi | 181Mi | 190Mi | 224Mi | 0% |
| monitoring | prometheus-operator | kube-prometheus-stack | 100m | 2m | 3m | 10m | 128Mi | 63Mi | 65Mi | 80Mi | 0% |
| prod | nodejs-fawkes-path | nodejs-fawkes-path | 100m | 3m | 5m | 10m | 128Mi | 56Mi | 56Mi | 72Mi | 1% |
| prod | python-fawkes-path | python-fawkes-path | 100m | 3m | 9m | 10m | 128Mi | 59Mi | 62Mi | 72Mi | 1% |
| staging | nodejs-fawkes-path | nodejs-fawkes-path | 100m | 3m | 5m | 10m | 128Mi | 66Mi | 66Mi | 80Mi | 1% |
| staging | python-fawkes-path | python-fawkes-path | 100m | 3m | 10m | 10m | 128Mi | 54Mi | 58Mi | 72Mi | 1% |
| tekton-pipelines-resolvers | tekton-pipelines-remote-resolvers | controller | 100m | 0m | 1m | 10m | 100Mi | 19Mi | 19Mi | 24Mi | 0% |
| monitoring | tempo | tempo | 100m | 8m | 9m | 20m | 384Mi | 358Mi | 471Mi | 472Mi | 0% |
| prod | beta-check-fawkes-path | beta-check-fawkes-path | 100m | 3m | 11m | 20m | 128Mi | 61Mi | 65Mi | 80Mi | 0% |
| staging | beta-check-fawkes-path | beta-check-fawkes-path | 100m | 3m | 11m | 20m | 128Mi | 53Mi | 57Mi | 64Mi | 0% |
| kyverno | kyverno-admission-controller | kyverno | 80m | 3m | 4m | 10m | 200Mi | 55Mi | 83Mi | 88Mi | 0% |
| fawkes | el-github-push-listener | event-listener | 100m | 0m | 39m | 40m | 64Mi | 66Mi | 67Mi | 80Mi | 1% |
| cloudnativepg-system | cloudnativepg-operator-cloudnative-pg | manager | 80m | 4m | 12m | 20m | 200Mi | 67Mi | 85Mi | 88Mi | 0% |
| argo-rollouts | argo-rollouts | argo-rollouts | 50m | 1m | 2m | 10m | 64Mi | 87Mi | 88Mi | 112Mi | 0% |
| argocd | argocd-dex-server | dex-server | 50m | 1m | 1m | 10m | 256Mi | 97Mi | 115Mi | 120Mi | 2% |
| argocd | argocd-redis | redis | 50m | 2m | 2m | 10m | 64Mi | 36Mi | 38Mi | 48Mi | 0% |
| argocd | argocd-server | server | 50m | 2m | 2m | 10m | 128Mi | 63Mi | 67Mi | 80Mi | 0% |
| chaos-mesh | chaos-controller-manager | chaos-mesh | 50m | 2m | 2m | 10m | 128Mi | 75Mi | 91Mi | 96Mi | 4% |
| chaos-mesh | chaos-daemon | chaos-daemon | 50m | 0m | 0m | 10m | 128Mi | 24Mi | 24Mi | 32Mi | 4% |
| external-secrets | external-secrets-operator | external-secrets | 50m | 1m | 1m | 10m | 128Mi | 57Mi | 58Mi | 72Mi | 0% |
| fawkes | dora-metrics | dora-metrics | 50m | 2m | 3m | 10m | 128Mi | 48Mi | 64Mi | 72Mi | 0% |
| fawkes | redis | redis | 50m | 6m | 6m | 10m | 64Mi | 8Mi | 12Mi | 16Mi | 6% |
| kube-system | azure-ip-masq-agent | azure-ip-masq-agent | 50m | 0m | 0m | 10m | 36Mi | 15Mi | 16Mi | 24Mi | 0% |
| kube-system | azure-npm | azure-npm | 50m | 1m | 4m | 10m | 300Mi | 69Mi | 80Mi | 88Mi | 0% |
| kube-system | cloud-node-manager | cloud-node-manager | 50m | 0m | 0m | 10m | 50Mi | 55Mi | 56Mi | 72Mi | 0% |
| kube-system | vpa-admission-controller | admission-controller | 50m | 1m | 1m | 10m | 200Mi | 36Mi | 41Mi | 48Mi | 1% |
| kube-system | vpa-recommender | recommender | 50m | 1m | 6m | 10m | 500Mi | 40Mi | 52Mi | 56Mi | 0% |
| kube-system | vpa-updater | updater | 50m | 1m | 2m | 10m | 500Mi | 44Mi | 50Mi | 56Mi | 0% |
| monitoring | alertmanager-prometheus-alertmanager | alertmanager | 50m | 0m | 0m | 10m | 64Mi | 27Mi | 28Mi | 32Mi | 0% |
| monitoring | alertmanager-prometheus-alertmanager | config-reloader | 50m | 0m | 0m | 10m | 32Mi | 14Mi | 15Mi | 24Mi | 0% |
| monitoring | prometheus-prometheus-prometheus | config-reloader | 50m | 0m | 0m | 10m | 32Mi | 20Mi | 20Mi | 24Mi | 0% |
| monitoring | prometheus-stack-kube-state-metrics | kube-state-metrics | 50m | 4m | 5m | 10m | 64Mi | 70Mi | 88Mi | 88Mi | 1% |
| monitoring | prometheus-stack-prometheus-node | node-exporter | 50m | 2m | 2m | 10m | 64Mi | 30Mi | 31Mi | 40Mi | 24% |
| monitoring | prometheus-stack-grafana | grafana-sc-dashboard | 50m | 1m | 15m | 20m | 64Mi | 108Mi | 109Mi | 136Mi | 12% |
| monitoring | prometheus-stack-grafana | grafana-sc-datasources | 50m | 0m | 15m | 20m | 64Mi | 79Mi | 80Mi | 96Mi | 25% |
| prod | java-fawkes-path | java-fawkes-path | 100m | 3m | 64m | 70m | 256Mi | 282Mi | 283Mi | 344Mi | 15% |
| staging | java-fawkes-path | java-fawkes-path | 100m | 3m | 67m | 70m | 256Mi | 284Mi | 285Mi | 344Mi | 14% |
| monitoring | otel-collector-opentelemetry-collector-agent | opentelemetry-collector | 150m | 95m | 102m | 130m | 384Mi | 342Mi | 353Mi | 416Mi | 0% |
| chaos-mesh | chaos-dashboard | chaos-dashboard | 25m | 1m | 1m | 10m | 256Mi | 83Mi | 86Mi | 104Mi | 0% |
| argocd | argocd-application-controller | application-controller | 100m | 51m | 84m | 90m | 256Mi | 797Mi | 922Mi | 960Mi | 3% |
| external-secrets | external-secrets-operator-webhook | webhook | 20m | 0m | 1m | 10m | 64Mi | 39Mi | 42Mi | 48Mi | 2% |
| kube-system | coredns-autoscaler | autoscaler | 20m | 0m | 1m | 10m | 10Mi | 17Mi | 17Mi | 24Mi | 0% |
| kube-system | konnectivity-agent-autoscaler | autoscaler | 20m | 0m | 1m | 10m | 10Mi | 18Mi | 18Mi | 24Mi | 0% |
| argocd | argocd-applicationset-controller | applicationset-controller | 10m | 3m | 4m | 10m | 96Mi | 146Mi | 162Mi | 176Mi | 4% |
| cert-manager | cert-manager | cert-manager-controller | 10m | 1m | 1m | 10m | 64Mi | 73Mi | 73Mi | 88Mi | 0% |
| cert-manager | cert-manager-cainjector | cert-manager-cainjector | 10m | 1m | 4m | 10m | 64Mi | 110Mi | 111Mi | 136Mi | 3% |
| cert-manager | cert-manager-webhook | cert-manager-webhook | 10m | 0m | 1m | 10m | 64Mi | 56Mi | 57Mi | 72Mi | 1% |
| fawkes | tekton-prune-runs | prune | 10m | 0m | 0m | 10m | 32Mi | 0Mi | 0Mi | 0Mi | 0% |
| ingress-nginx | ingress-nginx-defaultbackend | ingress-nginx-default-backend | 10m | 0m | 0m | 10m | 20Mi | 5Mi | 5Mi | 8Mi | 1% |
| kube-system | csi-azuredisk-node | azuredisk | 10m | 0m | 2m | 10m | 20Mi | 59Mi | 62Mi | 72Mi | 0% |
| kube-system | csi-azuredisk-node | liveness-probe | 10m | 0m | 0m | 10m | 20Mi | 21Mi | 21Mi | 32Mi | 0% |
| kube-system | csi-azuredisk-node | node-driver-registrar | 10m | 0m | 0m | 10m | 20Mi | 12Mi | 12Mi | 16Mi | 0% |
| kube-system | csi-azurefile-node | azfilesrefresh | 10m | 2m | 3m | 10m | 20Mi | 33Mi | 49Mi | 56Mi | 0% |
| kube-system | csi-azurefile-node | azurefile | 10m | 0m | 0m | 10m | 20Mi | 51Mi | 52Mi | 64Mi | 0% |
| kube-system | csi-azurefile-node | liveness-probe | 10m | 0m | 0m | 10m | 20Mi | 15Mi | 15Mi | 24Mi | 0% |
| kube-system | csi-azurefile-node | node-driver-registrar | 10m | 0m | 0m | 10m | 20Mi | 6Mi | 7Mi | 8Mi | 0% |
| kube-system | konnectivity-agent | konnectivity-agent | 20m | 12m | 13m | 20m | 20Mi | 22Mi | 23Mi | 32Mi | 0% |
| openbao | openbao | openbao | 50m | 28m | 42m | 50m | 128Mi | 54Mi | 66Mi | 72Mi | 8% |
| prod | 7bb33be7-da50-41aa-badb-fe2aab781e9c.smoke-test.1 | smoke-test | 10m | 0m | 0m | 10m | 16Mi | 0Mi | 0Mi | 0Mi | 0% |
| staging | 448e9d34-92c7-4b13-8e98-76876e494bd9.smoke-test.1 | smoke-test | 10m | 0m | 0m | 10m | 16Mi | 0Mi | 0Mi | 0Mi | 0% |
| kube-system | metrics-server | metrics-server-vpa | 5m | 0m | 0m | 10m | 30Mi | 36Mi | 37Mi | 48Mi | 9% |
| argocd | argocd-repo-server | repo-server | 50m | 31m | 83m | 90m | 128Mi | 286Mi | 341Mi | 344Mi | 76% |
| monitoring | prometheus-prometheus-prometheus | prometheus | 250m | 264m | 347m | 350m | 512Mi | 1637Mi | 1666Mi | 1968Mi | 0% |

Total CPU requested: 10021m; p95 sum: 1025m; suggested sum: 2930m.
85 containers had usage but no current CPU request (finished pods, or none set): not tabled.
