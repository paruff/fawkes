# Log Collection and Forwarding

## Note

**This platform uses OpenTelemetry Collector for log collection, not Fluent Bit.**

For log collection configuration, see:

- `platform/apps/opentelemetry/otel-collector-application.yaml` - OpenTelemetry Collector configuration
- `platform/apps/opentelemetry/README.md` - OpenTelemetry documentation

The OpenTelemetry Collector provides unified telemetry collection (logs, metrics, traces) with:

- Native Kubernetes metadata enrichment via k8sattributes processor
- Trace correlation support (traceId, spanId)
- Direct export to Loki (via OTLP)
- Efficient batching and buffering

## Historical Context

Fluent Bit was originally considered for log collection but was replaced by OpenTelemetry Collector to provide a unified observability pipeline. This decision aligns with:

- ADR-011: Centralized Log Management (superseded by ADR-035)
- ADR-013: Distributed Tracing
- ADR-035: Log Storage Migration from OpenSearch to Loki

The content below is kept for reference purposes only.

---

# Fluent Bit - Log Collection and Forwarding (Reference)

## Purpose

Fluent Bit is a lightweight, high-performance log processor and forwarder that collects logs from all Kubernetes pods and forwards them to Loki for centralized log management (ADR-035). Note: the live log path is the OpenTelemetry Collector, not a Fluent Bit DaemonSet; this README is a reference for the Fluent Bit option.

## Key Features

- **Low Resource Usage**: < 1MB memory footprint
- **High Performance**: 15k+ events/sec per core
- **Kubernetes Native**: Built-in Kubernetes metadata enrichment
- **Multiple Outputs**: Loki, S3, Kafka, etc.
- **Filtering**: Log parsing and transformation
- **Buffering**: Reliable log delivery with backpressure

## Architecture

```text
┌─────────────────────────────────────────────────────────────────┐
│                     Kubernetes Pods                              │
│  ├─ Application logs (stdout/stderr)                            │
│  └─ Container logs (/var/log/containers/*.log)                  │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                 Fluent Bit DaemonSet                             │
│  ├─ Input: tail /var/log/containers/*.log                      │
│  ├─ Parser: JSON, multiline, regex                             │
│  ├─ Filter: Kubernetes metadata enrichment                      │
│  └─ Output: Loki, S3, etc.                                      │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                          Loki                                    │
│  ├─ Label-indexed logs, queried with LogQL                      │
│  └─ Retention via retention_period (720h)                       │
└─────────────────────────────────────────────────────────────────┘
```

## Configuration

### Input Configuration

```yaml
[INPUT]
    Name              tail
    Path              /var/log/containers/*.log
    Parser            docker
    Tag               kube.*
    Refresh_Interval  5
    Mem_Buf_Limit     5MB
```

### Kubernetes Filter

Enriches logs with Kubernetes metadata:

```yaml
[FILTER]
    Name                kubernetes
    Match               kube.*
    Kube_URL            https://kubernetes.default.svc:443
    Kube_CA_File        /var/run/secrets/kubernetes.io/serviceaccount/ca.crt
    Kube_Token_File     /var/run/secrets/kubernetes.io/serviceaccount/token
    Merge_Log           On
    K8S-Logging.Parser  On
    K8S-Logging.Exclude On
```

### Loki Output

```yaml
[OUTPUT]
    Name            loki
    Match           *
    Host            loki.logging.svc.cluster.local
    Port            3100
    Labels          job=fluent-bit, cluster=fawkes
    Label_Keys      $kubernetes['namespace_name'],$kubernetes['pod_name']
    Retry_Limit     5
```

## Log Enrichment

Fluent Bit automatically adds Kubernetes metadata:

```json
{
  "log": "Application log message",
  "kubernetes": {
    "namespace_name": "fawkes",
    "pod_name": "myapp-5d7f9c-xyz",
    "container_name": "app",
    "labels": {
      "app": "myapp",
      "version": "v1.0.0"
    }
  },
  "@timestamp": "2024-12-13T18:00:00.000Z"
}
```

## Filtering and Parsing

### Multiline Logs

Handle Java stack traces and multi-line logs:

```yaml
[PARSER]
    Name        multiline-java
    Format      regex
    Regex       ^\d{4}-\d{2}-\d{2}
    Time_Key    time
    Time_Format %Y-%m-%d %H:%M:%S
```

### Exclude System Logs

```yaml
[FILTER]
    Name    grep
    Match   kube.*
    Exclude log kube-system
```

## Resource Management

Fluent Bit runs as a DaemonSet with resource limits:

```yaml
resources:
  requests:
    cpu: 100m
    memory: 128Mi
  limits:
    cpu: 500m
    memory: 256Mi
```

## Monitoring

Fluent Bit exposes Prometheus metrics:

```yaml
[SERVICE]
    HTTP_Server  On
    HTTP_Listen  0.0.0.0
    HTTP_Port    2020
```

Key metrics:

- `fluentbit_input_records_total` - Records received
- `fluentbit_output_records_total` - Records sent
- `fluentbit_output_errors_total` - Output errors

## Troubleshooting

### Check Fluent Bit Logs

```bash
# View logs from all nodes
kubectl logs -n logging daemonset/fluent-bit -f

# View logs from specific node
kubectl logs -n logging fluent-bit-<pod-id> -f
```

### Test Log Flow

```bash
# Create test pod
kubectl run test-logger --image=busybox --restart=Never -- sh -c "while true; do echo 'Test log message'; sleep 1; done"

# Check logs appear in Loki (LogQL via the query API)
curl -G "http://loki.logging.svc.cluster.local:3100/loki/api/v1/query_range" \
  --data-urlencode 'query={pod="test-logger"} |= "Test log message"'
```

### High Memory Usage

If Fluent Bit consumes too much memory:

1. Reduce `Mem_Buf_Limit` in input configuration
2. Increase `Flush` interval to reduce output frequency
3. Add filters to exclude verbose logs

## Related Documentation

- [Fluent Bit Documentation](https://docs.fluentbit.io/)
- [Kubernetes Logging](https://kubernetes.io/docs/concepts/cluster-administration/logging/)
