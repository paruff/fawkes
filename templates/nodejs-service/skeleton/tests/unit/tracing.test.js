const { startTracing } = require('../../src/tracing');

describe('startTracing', () => {
  it('does nothing when the SDK is disabled', () => {
    expect(startTracing({ OTEL_SDK_DISABLED: 'true' })).toBeNull();
  });

  it('does nothing under NODE_ENV=test, so unit tests never export spans', () => {
    expect(startTracing({ NODE_ENV: 'test' })).toBeNull();
  });

  it('starts an SDK otherwise, and it can be shut down', async () => {
    const sdk = startTracing({
      OTEL_SERVICE_NAME: 'tracing-test',
      OTEL_EXPORTER_OTLP_ENDPOINT: 'http://127.0.0.1:1',
    });
    expect(sdk).not.toBeNull();
    await sdk.shutdown();
  });
});
