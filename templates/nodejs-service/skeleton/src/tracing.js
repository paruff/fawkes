// OpenTelemetry tracing: OTLP gRPC -> Collector -> Tempo, like the Python golden path.
// Must run before express is loaded, so the HTTP and Express instrumentations can patch them.
const { NodeSDK } = require('@opentelemetry/sdk-node');
const { OTLPTraceExporter } = require('@opentelemetry/exporter-trace-otlp-grpc');
const { HttpInstrumentation } = require('@opentelemetry/instrumentation-http');
const { ExpressInstrumentation } = require('@opentelemetry/instrumentation-express');

const DEFAULT_ENDPOINT = 'http://otel-collector-opentelemetry-collector.monitoring.svc.cluster.local:4317';

// Returns the started SDK, or null when tracing is off (OTEL_SDK_DISABLED=true, or under unit tests).
function startTracing(env = process.env) {
  if (env.OTEL_SDK_DISABLED === 'true' || env.NODE_ENV === 'test') {
    return null;
  }
  const sdk = new NodeSDK({
    serviceName: env.OTEL_SERVICE_NAME || '${{ values.name }}',
    traceExporter: new OTLPTraceExporter({ url: env.OTEL_EXPORTER_OTLP_ENDPOINT || DEFAULT_ENDPOINT }),
    instrumentations: [new HttpInstrumentation(), new ExpressInstrumentation()],
  });
  sdk.start();
  return sdk;
}

module.exports = { startTracing };
