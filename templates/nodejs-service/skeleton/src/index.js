// Tracing first, so express is instrumented when it loads.
require('./tracing').startTracing();
const express = require('express');
const promClient = require('prom-client');
const winston = require('winston');

// Configure logger
const logger = winston.createLogger({
  level: process.env.LOG_LEVEL || 'info',
  format: winston.format.json(),
  transports: [
    new winston.transports.Console({
      format: winston.format.simple()
    })
  ]
});

// Create Express app
const app = express();
// Do not tell clients which framework answers.
app.disable('x-powered-by');
const port = process.env.PORT || 3000;

// Prometheus metrics
const register = new promClient.Registry();
promClient.collectDefaultMetrics({ register });

const httpRequestCounter = new promClient.Counter({
  name: 'http_requests_total',
  help: 'Total HTTP requests',
  labelNames: ['method', 'route', 'status'],
  registers: [register]
});

const httpRequestDuration = new promClient.Histogram({
  name: 'http_request_duration_seconds',
  help: 'HTTP request latency',
  labelNames: ['method', 'route', 'status'],
  registers: [register]
});

// Middleware
app.use(express.json());

// Metrics middleware
app.use((req, res, next) => {
  const start = Date.now();

  res.on('finish', () => {
    const duration = (Date.now() - start) / 1000;
    httpRequestCounter.labels(req.method, req.route?.path || req.path, res.statusCode).inc();
    httpRequestDuration.labels(req.method, req.route?.path || req.path, res.statusCode).observe(duration);
  });

  next();
});

// Logging middleware
app.use((req, res, next) => {
  // Strip line breaks so a request cannot forge log lines.
  const clean = (value) => String(value).replace(/[\r\n]/g, '');
  logger.info('request', { method: clean(req.method), path: clean(req.path) });
  next();
});

// Routes
app.get('/', (req, res) => {
  res.json({
    service: '${{ values.name }}',
    status: 'running',
    version: '0.1.0'
  });
});

app.get('/health', (req, res) => {
  res.json({
    status: 'UP',
    service: '${{ values.name }}'
  });
});

app.get('/ready', (req, res) => {
  // Add any readiness checks here (database connection, etc.)
  res.json({
    status: 'READY',
    service: '${{ values.name }}'
  });
});

app.get('/info', (req, res) => {
  res.json({
    name: '${{ values.name }}',
    description: '${{ values.description }}',
    version: '0.1.0'
  });
});

app.get('/metrics', async (req, res) => {
  res.set('Content-Type', register.contentType);
  res.end(await register.metrics());
});

// Error handler
app.use((err, req, res, _next) => {
  logger.error('Error:', err);
  res.status(500).json({ error: 'Internal server error' });
});

// Start server
if (require.main === module) {
  app.listen(port, () => {
    logger.info(`${{ values.name }} listening on port ${port}`);
  });
}

module.exports = app;
