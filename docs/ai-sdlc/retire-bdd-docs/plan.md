# Plan: point docs and CI at the tests that replaced tests/bdd (KL-19)

Part of paruff/fawkes#2714. Every live document, README and instruction file that ran or linked an old feature now
names its replacement: smoke tests for cluster checks (`tests/smoke/test_aks.py`, `test_ingress.py`, `test_logging.py`,
`test_backstage.py`, `test_argocd.py`, `test_azure_storage.py`), unit tests for repo checks (security plane, quality
gates, Unleash, DataHub, RAG), and the kept Gherkin next to each service. The service README checklist line now asks for
Gherkin next to the service where stakeholders read it.

CI (maintainer approved in session): the `python-bdd-acceptance` job in `code-quality.yml` only collected
`tests/bdd`, so it is removed with its summary rows; `idp-e2e-tests.yml` loses its `tests/bdd/**` trigger. Bandit keeps its `tests/bdd` exclude until the
deletion PR removes the directory (an old step file uses `shell=True`). The kept Gherkin already runs in the unit job and `service-python-tests.yml`. No required check
depends on the removed job.

Left as history: `docs/archive/`, `docs/ai-sdlc/`, the changelog and audit notes.

## Verification Strategy

- actionlint passes on both workflows; markdown lint passes.
- `grep -rn "tests/bdd"` over live docs finds only the history listed above and the replacement tests' docstrings.
