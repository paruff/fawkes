# Multi-stage Dockerfile for Node.js Express
# Stage 1: Build
FROM node:24.22.3-alpine AS build
WORKDIR /app

# Update packages for security
RUN apk upgrade --no-cache && \
    rm -rf /var/cache/apk/*

# Copy package files
COPY package*.json ./

# Install dependencies
RUN npm ci --only=production

# Stage 2: Runtime
FROM node:24.22.3-alpine
WORKDIR /app

# Update packages for security. The service starts with `node`; npm, npx and corepack are build tools,
# and their bundled tar, undici and brace-expansion carry the HIGH findings Trivy blocks on, so the
# runtime image does not ship them.
RUN apk upgrade --no-cache && \
    rm -rf /var/cache/apk/* \
      /usr/local/lib/node_modules/npm /usr/local/lib/node_modules/corepack \
      /usr/local/bin/npm /usr/local/bin/npx /usr/local/bin/corepack


# Copy dependencies from build stage
COPY --from=build /app/node_modules ./node_modules

# Copy application code
COPY src ./src
COPY package*.json ./

# Change ownership
RUN chown -R 65534:65534 /app

# Switch to non-root user
# 65534 is the base image's nobody user and group
USER 65534:65534
# Spans carry this service name; the collector endpoint defaults in src/tracing.js.
ENV OTEL_SERVICE_NAME=${{ values.name }}

# Expose port
EXPOSE 3000

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=40s --retries=3 \
  CMD node -e "require('http').get('http://localhost:3000/health', (r) => { process.exit(r.statusCode === 200 ? 0 : 1); });"

# Run application
CMD ["node", "src/index.js"]
