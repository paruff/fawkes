# Plan: Unit/integration test backfill for under-tested services (OC-6)

## Current State (measured via `pytest --cov`)

| Service | Coverage | Status |
|---------|----------|--------|
| ai-code-review | 63% | ⚠️ Below 80% |
| smart-alerting | 84% | ✅ |
| common | 85% | ✅ |
| dora-metrics | 87% | ✅ |
| fawkes-devex-service | 100% | ✅ |
| fawkes-telemetry-engine | 100% | ✅ |
| **anomaly-detection** | 0% (collection error) | ❌ |
| **devex-survey-automation** | 0% (collection error) | ❌ |
| **discovery-metrics** | 0% (missing psycopg2) | ❌ |
| **experimentation** | 0% (missing numpy) | ❌ |
| **feedback** | 0% (collection error) | ❌ |
| **feedback-bot** | 0% (collection error) | ❌ |
| **feedback-cli** | 0% (missing responses) | ❌ |
| **friction-bot** | 0% (test failures) | ❌ |
| **friction-cli** | 0% (missing rich) | ❌ |
| **insights** | 0% (missing psycopg2) | ❌ |
| **nps** | 0% (missing asyncpg) | ❌ |
| **space-metrics** | 0% (collection errors) | ❌ |
| **tracer-bullet** | 0% (no cov line) | ❌ |
| **vsm** | 0% (collection error) | ❌ |
| **analytics-dashboard** | N/A (no tests dir) | ❌ |
| **data-api** | N/A (no tests dir) | ❌ |
| **mcp-k8s-server** | N/A (no tests dir) | ❌ |
| **samples** | N/A (no tests dir) | ❌ |

## Coverage Floor: 60%

Services **below 60%** or **effectively 0%** due to collection errors:
- All services with collection errors (effectively 0%)
- ai-code-review (63% - technically above 60% but needs improvement)
- Services with no test directory (0%)

## Root Cause Analysis

Most "0% coverage" services have **test collection errors** caused by **missing dependencies** in the test environment, not actual lack of tests. The test files exist but can't be imported.

### Missing Dependencies by Service

| Service | Missing Dependency | Fix |
|---------|-------------------|-----|
| discovery-metrics | psycopg2 | Add to requirements-dev.txt |
| insights | psycopg2 | Add to requirements-dev.txt |
| experimentation | numpy | Add to requirements-dev.txt |
| feedback-cli | responses | Add to requirements-dev.txt |
| friction-cli | rich | Add to requirements-dev.txt |
| nps | asyncpg | Add to requirements-dev.txt |
| anomaly-detection | (import errors in test modules) | Fix test imports |
| devex-survey-automation | (app module import error) | Fix test imports |
| feedback | (app import error) | Fix test imports |
| feedback-bot | (test import error) | Fix test imports |
| space-metrics | (test import errors) | Fix test imports |
| vsm | (test import error) | Fix test imports |
| friction-bot | (test failures - slack/mattermost signature verification) | Fix test mocking |

### Services Needing Test Directory Creation

| Service | Type | Suggested Approach |
|---------|------|-------------------|
| analytics-dashboard | FastAPI service | Add unit tests for endpoints, health checks |
| data-api | FastAPI service | Add unit tests for endpoints, health checks |
| mcp-k8s-server | MCP server | Add unit tests for tools, integration tests |
| samples | Example services | Add basic smoke tests |

## Implementation Plan

### Phase 1: Fix Missing Dependencies (Quick Wins)

Add missing test dependencies to each service's `requirements-dev.txt` or `pyproject.toml`:

1. `services/discovery-metrics/requirements-dev.txt` → add `psycopg2-binary`
2. `services/insights/requirements-dev.txt` → add `psycopg2-binary`
3. `services/experimentation/requirements-dev.txt` → add `numpy`
4. `services/feedback-cli/requirements-dev.txt` → add `responses`
5. `services/friction-cli/requirements-dev.txt` → add `rich`
6. `services/nps/requirements-dev.txt` → add `asyncpg`

### Phase 2: Fix Test Collection Errors

Fix import errors in test files:

1. **anomaly-detection**: Fix `test_detection_algorithms.py` and `test_detector.py` imports
2. **devex-survey-automation**: Fix `test_main.py` app module import
3. **feedback**: Fix `test_admin_token.py` app import
4. **feedback-bot**: Fix `test_main.py` import
5. **space-metrics**: Fix test imports
6. **vsm**: Fix test imports

### Phase 3: Fix Test Failures

1. **friction-bot**: Fix Slack/Mattermost signature verification tests (mock HMAC verification)

### Phase 4: Create Tests for Services Without Test Directory

Create minimal test structure for:
1. `analytics-dashboard` - unit tests for main endpoints
2. `data-api` - unit tests for main endpoints
3. `mcp-k8s-server` - unit tests for MCP tools
4. `samples` - basic smoke tests

### Phase 5: Improve ai-code-review Coverage

Target: raise from 63% to ≥80%
Focus areas: `integrations/sonarqube.py` (87%), `tests/unit/test_main.py` (95%)

## Verification Strategy

For each service fixed:
1. **Red**: Run `pytest --cov` → confirm coverage < 60% or collection error
2. **Fix**: Add dependencies / fix imports / add tests
3. **Green**: Run `pytest --cov` → confirm coverage ≥ 60%
4. **CI**: Verify 3 consecutive CI runs green (no flakes)
5. **No skip markers**: Ensure no `@pytest.mark.skip` added

## Target Module Count

- **Immediate fix (deps)**: 6 services
- **Test fixes**: 7 services
- **New test dirs**: 4 services
- **Coverage improvement**: 1 service

Total: 18 services brought to ≥60% coverage floor.

## Acceptance Criteria

1. ✅ All services report coverage ≥ 60% via `pytest --cov`
2. ✅ All tests pass deterministically (3 consecutive CI runs green)
3. ✅ No `@pytest.mark.skip` markers added
4. ✅ No collection errors in any service
