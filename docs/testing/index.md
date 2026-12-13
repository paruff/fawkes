# Testing Documentation

This section covers testing strategies, implementations, and best practices for the Fawkes platform.

## Testing Strategy

Fawkes implements comprehensive testing at all levels to ensure platform reliability and quality.

- [Test Automation Pattern](../patterns/test-automation.md) - Testing best practices and patterns

## Testing Types

### Unit Testing

- Run unit tests with: `make test-unit` or `pytest tests/unit -v`

### Integration Testing

- Run integration tests with: `make test-integration` or `pytest tests/integration -v`

### End-to-End Testing

- Run E2E tests with: `make test-e2e-all`

### Acceptance Testing

- Product Gherkin runs with each service's tests or the unit job; see `tests/acceptance/README.md`. Cluster checks: `make test-live`.

## User Experience Testing

### Accessibility Testing

- [Accessibility Testing Guide](../how-to/accessibility-testing-guide.md) - How to test for accessibility

### Usability Testing

- [Usability Testing Guide](../how-to/usability-testing-guide.md) - Conducting usability tests

## Infrastructure Testing

## Validation & Acceptance

### Epic Validation

- [AT-E1-006 Validation Coverage](../AT-E1-006-VALIDATION-COVERAGE.md) - Acceptance test coverage

### Component Validation

- [OpenTelemetry Validation](../validation/OPENTELEMETRY_VALIDATION.md) - Telemetry validation
- [Azure AKS Validation Checklist](../runbooks/azure-aks-validation-checklist.md) - AKS validation

## Testing Commands

```bash
# Run all tests
make test-all

# Run specific test types
make test-unit          # Unit tests
make test-integration   # Integration tests
make test-live         # Cluster acceptance (smoke) tests
make test-e2e-all      # All E2E tests

# Run specific validation tests
make validate-plane-cluster  # AKS cluster
make validate-plane-gitops  # GitOps/ArgoCD
make validate-plane-portal  # Backstage
```

## Related Documentation

- [Development Guide](../development.md) - Development and testing setup
- [How-To Guides](../how-to/index.md) - Step-by-step testing guides
- [Troubleshooting](../troubleshooting.md) - Common testing issues
- [Runbooks](../runbooks/) - Operational testing procedures
