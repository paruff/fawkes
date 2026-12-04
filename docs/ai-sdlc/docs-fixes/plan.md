# Plan: Fix Architecture Drift in Documentation

## Context

Documentation claimed 17 microservices were consolidated into 2 domain monoliths (`fawkes-telemetry-engine`, `fawkes-devex-service`) with shared `services/common/` library. Reality: 17 services still exist independently; monolith directories exist only as empty `__pycache__` residue.

## Changes

- `docs/ARCHITECTURE.md`: Update Platform Services section to reflect current 17-service state
- `docs/DEPLOYMENT_STRATEGY.md`: Mark 17→2 monoliths as PLANNED NOT STARTED
- `docs/KNOWN_LIMITATIONS.md`: Update KL-01, KL-04, KL-17 headers to match reality
- `platform/apps/README.md`: Remove DevLake from components table (decommissioned)
- `platform/bootstrap/platform-applicationset.yaml`: Remove DevLake reference

## Verification Strategy

- [ ] Documentation accurately reflects current code state (17 services, not 2 monoliths)
- [ ] No references to non-existent monolith directories in documentation
- [ ] DevLake references removed from platform components table
- [ ] KL-04 accurately describes Azure module duplication status
- [ ] KL-17 explicitly states monolith migration is NOT STARTED
- [ ] No functional changes - pure documentation updates

## Acceptance Criteria

- All modified .md files pass markdown lint
- No broken links in modified files
- `pre-commit run --all-files` passes
