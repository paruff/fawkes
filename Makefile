.PHONY: preflight hooks-env hooks-doctor lint-go test-policies test-coverage test-coverage-services test-infra test-live test-live-lan check-lan-cluster test-fullclean doctor terraform-clean help list-epic-checks validate validate-cluster sync pre-commit-setup format format-check lint lint-base lint-lang lint-tool lint-platform validate-research-structure validate-at-e0-001 validate-at-e0-002 validate-plane-cluster validate-plane-gitops validate-plane-portal validate-at-e1-004 validate-plane-devsecops validate-plane-observability validate-plane-registry validate-plane-registry-harbor validate-plane-platform-e2e validate-at-beta-04 validate-at-e2-001 validate-at-e2-002 validate-at-e2-003 validate-at-e2-004 validate-at-e2-005 validate-at-e2-006 validate-at-e2-007 validate-at-e2-008 validate-at-e2-009 validate-at-e2-010 validate-at-e3-001 validate-at-e3-002 validate-at-e3-003 validate-at-e3-004 validate-at-e3-005 validate-at-e3-006 validate-at-e3-007 validate-at-e3-008 validate-at-e3-009 validate-at-e3-010 validate-at-e3-011 validate-at-e3-012 validate-epic-3-final validate-discovery-metrics test-e2e-argocd test-e2e-integration test-e2e-integration-verbose test-e2e-integration-dry-run test-e2e-all terraform-test terraform-test-integration terraform-test-e2e terraform-test-cost terraform-test-all dev-up dev-down dev-status check-deps dojo-validate

# Variables
NAMESPACE ?= fawkes-local
COMPONENT ?= all
ENVIRONMENT ?= dev
AZURE_RESOURCE_GROUP ?= fawkes-dev-rg
AZURE_CLUSTER_NAME ?= fawkes-dev-aks
ARGO_NAMESPACE ?= argocd
PLATFORM_NAMESPACE ?= fawkes
# fawkes-dev-aks is 1 system + 1 user node (infra/azure/terraform.tfvars); raise for prod.
AKS_MIN_NODES ?= 2
# KUBE_CONTEXT=<context>: run cluster targets against that context only, through a
# one-context kubeconfig, so a script can never switch the caller's context (#2903).
ifdef KUBE_CONTEXT
export KUBECONFIG := $(shell f=$$(mktemp -t fawkes-kubeconfig.XXXXXX) && kubectl config view --minify --flatten --context '$(KUBE_CONTEXT)' > $$f 2> /dev/null && echo $$f)
ifeq ($(KUBECONFIG),)
$(error KUBE_CONTEXT=$(KUBE_CONTEXT): no such kube context)
endif
endif
# promtool from the same Prometheus 3.5.4 image the rules are tested against; never a host install.
PROMTOOL_IMAGE ?= prom/prometheus:v3.5.4@sha256:a75c5a35bc21d7afe69551eefa3cb1e1fb1775fe759408007a66b54ec3de1f29
# Kyverno CLI = appVersion of the chart platform/apps/kyverno deploys (3.9.2 -> v1.19.2); run in Docker, never installed.
KYVERNO_CLI_IMAGE ?= ghcr.io/kyverno/kyverno-cli:v1.19.2
# Same golangci-lint version and config as the Go Linting job in code-quality.yml.
GOLANGCI_LINT_IMAGE ?= golangci/golangci-lint:v2.12.2
# Shell scripts excluded from shfmt (contains intentional non-standard formatting)
SHFMT_EXCLUDE_PATTERN := buildplatform.sh

help: ## Show this help message
	@echo "Fawkes: start here (who runs it, and what you get):"
	@grep -E '^[a-zA-Z0-9_-]+:.*?## .*$$' journeys.mk | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-26s\033[0m %s\n", $$1, $$2}'
	@echo ""
	@echo "All other commands:"
	@grep -E '^[a-zA-Z0-9_-]+:.*?## .*$$' Makefile | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2}'
	@echo ""
	@echo "Epic and acceptance-test checks: make list-epic-checks"

list-epic-checks: ## List the epic and acceptance-test checks, grouped by what they prove
	@grep -E '^[a-zA-Z0-9_-]+:.*#! \[' Makefile | sed -E 's/^([a-zA-Z0-9_-]+):.*#! \[([^]]+)\] (.*)$$/\2|\1|\3/' | sort -t'|' -k1,1 -k2,2 \
		| awk -F'|' '$$1 != g {g = $$1; printf "%s:\n", g} {printf "  \033[36m%-28s\033[0m %s\n", $$2, $$3}'

clean: terraform-clean ## Remove agent tooling caches, generated output, and build artifacts
	rm -rf .opencode/node_modules/
	rm -rf .agents/logs/
	rm -rf __pycache__/ .pytest_cache/ .mypy_cache/ .ruff_cache/
	find . -name '*.pyc' -delete
	rm -f ci-diagnosis.md ci-fix-report.md
	@echo "Cleaned agent tooling caches and build artifacts"

terraform-clean: ## Remove .terraform/ provider caches under infra/ (safe: never touches .terraform.lock.hcl or *.tfstate*)
	@BEFORE=$$(find infra -type d -name .terraform -exec du -ck {} + 2>/dev/null | tail -1 | cut -f1); \
	find infra -type d -name .terraform -prune -exec rm -rf {} +; \
	echo "Reclaimed ~$$((BEFORE / 1024))M of Terraform provider caches (re-fetched on next terraform init)"

# ─── Local platform (k3d) ───────────────────────────────────────────────────

check-deps: ## Verify docker, k3d, kubectl, helm are installed
	@command -v docker  >/dev/null 2>&1 || (echo "❌ docker required — https://docs.docker.com/get-docker/" && exit 1)
	@command -v k3d     >/dev/null 2>&1 || (echo "❌ k3d required — brew install k3d  OR  https://k3d.io" && exit 1)
	@command -v kubectl >/dev/null 2>&1 || (echo "❌ kubectl required — brew install kubectl" && exit 1)
	@command -v helm    >/dev/null 2>&1 || (echo "❌ helm required — brew install helm" && exit 1)
	@echo "✅ All prerequisites found"

dev-up: check-deps ## Bring up local Fawkes platform (k3d + ArgoCD + OpenBao + Backstage + Prometheus/Grafana + podinfo)
	@./scripts/dev-up.sh

dev-down: ## Tear down the local Fawkes k3d cluster
	@./scripts/dev-down.sh

dev-status: ## Print service URLs and credentials for the local environment
	@./scripts/dev-status.sh


validate: ## The local gate: every pre-commit hook on all files; needs no cluster
	@pre-commit run --all-files

validate-cluster: ## Validate manifests and run policy checks against a live namespace
	@./infra/local-dev/validate.sh $(NAMESPACE)

validate-resources: ## Validate resource usage stays within 70% target
	@./scripts/validate-resource-usage.sh --namespace $(NAMESPACE) --target-cpu 70 --target-memory 70

validate-research-structure: ## Validate user research repository structure
	@python3 scripts/validate-research-structure.py

sync: ## Sync to GitOps for environment (ENVIRONMENT=dev|prod)
	@./infra/local-dev/sync-to-argocd.sh $(ENVIRONMENT)

# Pinned in requirements-dev.txt (ADR-034). macOS has no `pip`, so prefer uv.
PRE_COMMIT_VERSION := $(shell sed -n 's/^pre-commit==//p' requirements-dev.txt)

pre-commit-setup: ## Install the pinned pre-commit (uv, Python 3.14) and the git hooks
	@if command -v uv > /dev/null; then \
	  uv tool install --python 3.14 "pre-commit==$(PRE_COMMIT_VERSION)"; \
	else \
	  python3 -m pip install --user "pre-commit==$(PRE_COMMIT_VERSION)"; \
	fi
	@command -v pre-commit > /dev/null || echo "⚠️  pre-commit is not on PATH; add \$$HOME/.local/bin to PATH in ~/.zprofile"
	@PATH="$$HOME/.local/bin:$$(python3 -m site --user-base)/bin:$$PATH" pre-commit install
	@echo "✅ Pre-commit hooks installed"

terraform-validate: ## Validate Terraform configurations
	@cd infra/terraform && terraform fmt -check -recursive
	@cd infra/terraform && terraform validate

terraform-test: ## Run Terratest validation tests (no resources deployed)
	@cd tests/terratest && go test -v -timeout 30m -run "Validation"

terraform-test-integration: ## Run Terratest integration tests (deploys real resources)
	@echo "⚠️  WARNING: This will create real Azure resources and incur costs"
	@echo "Press Ctrl+C to cancel, or wait 5 seconds to continue..."
	@sleep 5
	@cd tests/terratest && RUN_TERRAFORM_INTEGRATION_TESTS=true go test -v -timeout 45m -parallel 2 -run "Module$$"

terraform-test-e2e: ## Run Terratest E2E tests (expensive, 30+ minutes)
	@echo "⚠️  WARNING: This will create extensive Azure resources and cost $10-20"
	@echo "Press Ctrl+C to cancel, or wait 10 seconds to continue..."
	@sleep 10
	@cd tests/terratest && RUN_TERRAFORM_E2E_TESTS=true go test -v -timeout 90m -run "E2E"

terraform-test-cost: ## Run Terratest cost estimation tests
	@cd tests/terratest && RUN_TERRAFORM_COST_TESTS=true go test -v -timeout 15m -run "Cost"

terraform-test-all: terraform-test terraform-test-integration terraform-test-e2e terraform-test-cost ## Run all Terratest tests

k8s-validate: ## Validate Kubernetes manifests
	@kubeval manifests/**/*.yaml
	@kustomize build manifests/overlays/local | kubectl apply --dry-run=client -f -

lint: validate ## Run all linters (alias of validate)

lint-base: ## Run base hooks (whitespace, YAML/JSON syntax, secrets, formatting)
	@pre-commit run trailing-whitespace --all-files
	@pre-commit run end-of-file-fixer --all-files
	@pre-commit run check-yaml --all-files
	@pre-commit run check-json --all-files
	@pre-commit run check-added-large-files --all-files
	@pre-commit run check-merge-conflict --all-files
	@pre-commit run mixed-line-ending --all-files
	@pre-commit run detect-private-key --all-files
	@pre-commit run insert-license --all-files

lint-lang: ## Run language hooks (Python, Shell, Go, Markdown)
	@pre-commit run ruff --all-files
	@pre-commit run ruff-format --all-files
	@pre-commit run flake8 --all-files
	@pre-commit run shellcheck --all-files
	@pre-commit run shfmt --all-files
	@pre-commit run golangci-lint --all-files
	@pre-commit run markdownlint --all-files

lint-go: ## golangci-lint on tests/terratest exactly as CI runs it (Docker; the pre-commit hook lints nothing from the repo root)
	docker run --rm -v "$(CURDIR)":/w -v "$(HOME)/go/pkg/mod":/go/pkg/mod -w /w/tests/terratest $(GOLANGCI_LINT_IMAGE) golangci-lint run --timeout=12m --config ../../.golangci.yml

lint-tool: ## Run tool hooks (YAML lint, Terraform fmt/validate/tflint)
	@pre-commit run yamllint --all-files
	@pre-commit run terraform_fmt --all-files
	@pre-commit run terraform_validate --hook-stage pre-push --all-files
	@pre-commit run terraform_tflint --all-files
	@pre-commit run terraform_docs --all-files

lint-platform: ## Run platform hooks (K8s, ArgoCD, Helm, Backstage, MkDocs, security)
	@pre-commit run kubeval --hook-stage pre-push --all-files
	@pre-commit run kustomize-validate --all-files
	@pre-commit run backstage-catalog-validate --all-files
	@pre-commit run argocd-validate --hook-stage pre-push --all-files
	@pre-commit run helm-lint --all-files
	@pre-commit run check-k8s-secrets --all-files
	@pre-commit run mkdocs-validate --hook-stage pre-push --all-files
	@pre-commit run gitleaks --all-files

format: ## Apply all code formatters (Ruff, shfmt, terraform fmt)
	@echo "🎨 Formatting Python with Ruff..."
	@if command -v ruff > /dev/null 2>&1; then \
		ruff format .; \
	else \
		echo "⚠️  ruff not installed, skipping Python formatting"; \
	fi
	@echo "🎨 Formatting shell scripts with shfmt..."
	@if command -v shfmt > /dev/null 2>&1; then \
		find . -name "*.sh" -not -path "./.git/*" | grep -vF '/$(SHFMT_EXCLUDE_PATTERN)' | xargs -r shfmt -i 2 -ci -bn -sr -w; \
	else \
		echo "⚠️  shfmt not installed, skipping shell formatting"; \
	fi
	@echo "🎨 Formatting Terraform with terraform fmt..."
	@if command -v terraform > /dev/null 2>&1; then \
		terraform fmt -recursive infra/; \
	else \
		echo "⚠️  terraform not installed, skipping Terraform formatting"; \
	fi
	@echo "✅ Formatters applied (install missing tools above to format all file types)"

format-check: ## Check formatting without applying changes (fails if any files need formatting)
	@echo "🔍 Checking Python formatting with Ruff..."
	@if command -v ruff > /dev/null 2>&1; then \
		ruff format --check --diff .; \
	else \
		echo "⚠️  ruff not installed, skipping Python format check (install ruff to enforce)"; \
	fi
	@echo "🔍 Checking shell script formatting with shfmt..."
	@if command -v shfmt > /dev/null 2>&1; then \
		find . -name "*.sh" -not -path "./.git/*" | grep -vF '/$(SHFMT_EXCLUDE_PATTERN)' | xargs -r shfmt -i 2 -ci -bn -sr -d; \
	else \
		echo "⚠️  shfmt not installed, skipping shell format check (install shfmt to enforce)"; \
	fi
	@echo "🔍 Checking Terraform formatting..."
	@if command -v terraform > /dev/null 2>&1; then \
		terraform fmt -check -recursive infra/; \
	else \
		echo "⚠️  terraform not installed, skipping Terraform format check (install terraform to enforce)"; \
	fi
	@echo "✅ Format checks completed (install missing tools above to check all file types)"

test-unit: ## Run unit tests
	@pytest tests/unit -v

test-bats: ## Run BATS tests for shell scripts
	@./tests/bats/run-tests.sh

test-bats-coverage: ## Run BATS tests with coverage reporting
	@./tests/bats/run-tests.sh --coverage

test-integration: ## Run integration tests
	@pytest tests/integration -v

test-all: test-unit test-bats test-integration ## Run all tests (BDD deprecated, see KL-19); service coverage is make test-coverage-services, and pre-push checks changed services

test-coverage: ## tests/unit coverage (same flags and 80% gate as CI; measures only tests/unit helpers, see test-coverage-services); report in coverage.xml + htmlcov/
	@pytest --cov=. --cov-report=term-missing --cov-report=xml --cov-report=html --cov-fail-under=80 tests/unit/

test-coverage-services: ## Per-service coverage table for services/* (slow, ~13 min); FAIL_UNDER=<pct> turns it into a gate
	@./scripts/coverage-services.sh

test-policies: ## Run Kyverno policy tests (tests/kyverno) against platform/policies, no cluster
	docker run --rm -v "$(CURDIR):/w" -w /w $(KYVERNO_CLI_IMAGE) test tests/kyverno

test-infra: lint-tool lint-platform test-policies terraform-test ## IaC and manifest gates, no cluster: tflint, kubeconform, helm lint, kyverno/argo render, Terratest validate

test-live: validate-e1 ## Against a real cluster (KUBECONFIG): smoke + every E1 plane acceptance test; wide nightly/staging check, not per-PR
	@pytest tests/smoke -m smoke -v

# Release gate (#2724): the cluster/Argo CD smoke tests that hold on any k3s (see scripts/test-live-lan.sh).
LAN_CONTEXT ?= k3s-lan
test-live-lan: ## RELEASE GATE: cluster + Argo CD smoke tests on the LAN k3s (LAN_CONTEXT, default k3s-lan)
	@LAN_CONTEXT=$(LAN_CONTEXT) ./scripts/test-live-lan.sh

check-lan-cluster: ## Is the LAN k3s healthy, degraded or unreachable? (read-only; exit 0/1/2)
	@LAN_CONTEXT=$(LAN_CONTEXT) ./scripts/check-lan-cluster.sh

preflight: ## Is Fawkes ready? Read-only; each failed check prints its fix (FOR=test|deploy CLUSTER=aks|lan|all PLAN=1)
	@LAN_CONTEXT=$(LAN_CONTEXT) ./scripts/preflight.sh --for $(or $(FOR),test) --cluster $(or $(CLUSTER),all) $(if $(PLAN),--plan)

test-full: test-all test-infra test-live ## Everything, for the nightly/staging gate

test-e2e-argocd: ## Run ArgoCD E2E sync tests
	@command -v argocd >/dev/null || { echo "argocd CLI missing: https://argo-cd.readthedocs.io/en/stable/cli_installation/ (prebuilt binary; do not build from source)"; exit 1; }
	@./tests/e2e/argocd-sync-test.sh --namespace $(ARGO_NAMESPACE)

test-e2e-integration: ## Run complete E2E integration test (scaffold → deploy → metrics)
	@./tests/e2e/run-e2e-integration-test.sh --namespace $(NAMESPACE) --argocd-ns $(ARGO_NAMESPACE)

test-e2e-integration-verbose: ## Run E2E integration test with verbose output
	@./tests/e2e/run-e2e-integration-test.sh --namespace $(NAMESPACE) --argocd-ns $(ARGO_NAMESPACE) --verbose

test-e2e-integration-dry-run: ## Show what E2E test would do without executing
	@./tests/e2e/run-e2e-integration-test.sh --dry-run

test-e2e-all: test-e2e-argocd test-e2e-integration ## Run all E2E tests

# Meta-targets for validation groups
validate-e0: validate-at-e0-001 validate-at-e0-002 #! [Whole epics] Run all Epic 0 validations
validate-e1: validate-plane-cluster validate-plane-gitops validate-plane-portal validate-plane-devsecops validate-plane-observability validate-plane-registry validate-plane-platform-e2e #! [Whole epics] Run all Epic 1 validations (E1-004 is Tekton, not Jenkins)
validate-e2: validate-at-e2-001 validate-at-e2-002 validate-at-e2-003 validate-at-e2-004 validate-at-e2-005 validate-at-e2-006 validate-at-e2-007 validate-at-e2-008 validate-at-e2-009 validate-at-e2-010 #! [Whole epics] Run all Epic 2 validations
validate-e3: validate-at-e3-001 validate-at-e3-002 validate-at-e3-003 validate-at-e3-004 validate-at-e3-005 validate-at-e3-006 validate-at-e3-007 validate-at-e3-008 validate-at-e3-009 validate-at-e3-010 validate-at-e3-011 validate-at-e3-012 #! [Whole epics] Run all Epic 3 validations
validate-all: validate-e0 validate-e1 validate-e2 validate-e3 validate-epic-3-final validate-discovery-metrics #! [Whole epics] Run all acceptance validations

validate-at-e0-001: #! [Code quality] Run AT-E0-001 acceptance test validation for Code Quality Standards
	@./scripts/validate-at-e0-001.sh

validate-at-e0-002: #! [Code quality] Run AT-E0-002 acceptance test validation for Script Refactoring
	@./scripts/validate-at-e0-002.sh

validate-plane-cluster: ## Run AT-E1-001 acceptance test validation for AKS cluster
	@./scripts/validate-plane-cluster.sh --resource-group $(AZURE_RESOURCE_GROUP) --cluster-name $(AZURE_CLUSTER_NAME) --min-nodes $(AKS_MIN_NODES)

validate-plane-gitops: ## Run AT-E1-002 acceptance test validation for GitOps/ArgoCD
	@./scripts/validate-plane-gitops.sh --namespace $(ARGO_NAMESPACE)

validate-plane-portal: ## Run AT-E1-003 acceptance test validation for Backstage Developer Portal
	@./scripts/validate-plane-portal.sh --namespace $(PLATFORM_NAMESPACE)

validate-at-e1-004: #! [Delivery pipeline] Run AT-E1-004 acceptance test validation for Tekton CI/CD (replaced Jenkins)
	@./scripts/validate-golden-path-pipeline.sh --namespace $(PLATFORM_NAMESPACE)

validate-plane-devsecops: ## Run AT-E1-005 acceptance test validation for DevSecOps Security Scanning
	@./scripts/validate-plane-devsecops.sh --namespace $(PLATFORM_NAMESPACE)

validate-plane-observability: ## Run AT-E1-006 acceptance test validation for Observability Stack (Prometheus/Grafana)
	@./scripts/validate-plane-observability.sh --namespace monitoring --argocd-namespace $(ARGO_NAMESPACE)

validate-plane-registry: ## AT-E1-009 registry plane, any provider: REGISTRY=ghcr.io/org|<acr>.azurecr.io|<ecr host>|harbor.x REGISTRY_USERNAME/PASSWORD
	@./scripts/validate-plane-registry.sh

validate-plane-registry-harbor: ## Harbor-specific in-cluster checks (self-hosted option)
	@./scripts/validate-plane-registry-harbor.sh --namespace $(PLATFORM_NAMESPACE)

validate-at-beta-04: ## Run AT-BETA-04-01 acceptance test validation for SSO
	@./scripts/validate-at-beta-04-sso.sh --argocd-namespace $(ARGO_NAMESPACE) --grafana-namespace monitoring --backstage-namespace fawkes

validate-plane-platform-e2e: ## Run AT-E1-012 acceptance test validation for Full Platform Workflow
	@./scripts/validate-plane-platform-e2e.sh --verify-metrics --verify-observability

validate-at-e2-001: #! [AI assistance] Run AT-E2-001 acceptance test validation for AI Coding Assistant (GitHub Copilot)
	@./scripts/validate-at-e2-001.sh --namespace $(NAMESPACE)

validate-at-e2-002: #! [AI assistance] Run AT-E2-002 acceptance test validation for RAG Service
	@./scripts/validate-at-e2-002.sh --namespace $(NAMESPACE)

validate-at-e2-003: #! [Data] Run AT-E2-003 acceptance test validation for DataHub Data Catalog
	@./scripts/validate-at-e2-003.sh --namespace $(NAMESPACE)

validate-at-e2-004: #! [Data] Run AT-E2-004 acceptance test validation for Data Quality (Great Expectations)
	@./scripts/validate-at-e2-004.sh --namespace $(NAMESPACE)

validate-at-e2-005: #! [Value stream and feedback] Run AT-E2-005 acceptance test validation for VSM (Value Stream Mapping)
	@./scripts/validate-at-e2-005.sh --namespace $(NAMESPACE)

validate-at-e2-006: #! [AI assistance] Run AT-E2-006 acceptance test validation for AI Governance
	@./scripts/validate-at-e2-006.sh --namespace $(NAMESPACE)

validate-at-e2-007: #! [AI assistance] Run AT-E2-007 acceptance test validation for AI Code Review Bot
	@./scripts/validate-at-e2-007.sh --namespace $(NAMESPACE)

validate-at-e2-008: #! [Data] Run AT-E2-008 acceptance test validation for Unified GraphQL Data API
	@./scripts/validate-at-e2-008.sh --namespace $(NAMESPACE)

validate-at-e2-009: #! [AI assistance] Run AT-E2-009 acceptance test validation for AI Observability Dashboard
	@./scripts/validate-at-e2-009.sh --namespace $(NAMESPACE)

validate-at-e2-010: #! [Value stream and feedback] Run AT-E2-010 acceptance test validation for Feedback Analytics Dashboard
	@./scripts/validate-at-e2-010.sh --namespace $(NAMESPACE)

validate-at-e3-001: #! [Product research and analytics] Run AT-E3-001 acceptance test validation for Research Infrastructure
	@./scripts/validate-at-e3-001.sh --namespace $(NAMESPACE)

validate-at-e3-002: #! [Product research and analytics] Run AT-E3-002 acceptance test validation for SPACE Framework Implementation
	@./scripts/validate-at-e3-002.sh $(NAMESPACE)

validate-at-e3-003: #! [Value stream and feedback] Run AT-E3-003 acceptance test validation for Multi-Channel Feedback System
	@./scripts/validate-at-e3-003.sh --namespace $(NAMESPACE) --monitoring-ns monitoring

validate-at-e3-004: #! [Design and accessibility] Run AT-E3-004 acceptance test validation for Design System Component Library
	@./scripts/validate-at-e3-004.sh

validate-at-e3-005: #! [Product research and analytics] Run AT-E3-005 acceptance test validation for Journey Mapping
	@./scripts/validate-at-e3-005.sh

validate-at-e3-009: #! [Design and accessibility] Run AT-E3-009 acceptance test validation for Accessibility WCAG 2.1 AA
	@./scripts/validate-at-e3-009.sh --namespace $(NAMESPACE)

validate-at-e3-006: #! [Feature flags] Run AT-E3-006 acceptance test validation for Feature Flags (Unleash)
	@./scripts/validate-at-e3-006.sh --namespace $(NAMESPACE)

validate-at-e3-007: #! [Product research and analytics] Run AT-E3-007 acceptance test validation for Event Tracking Infrastructure
	@./scripts/validate-at-e3-007.sh --namespace $(NAMESPACE)

validate-at-e3-008: #! [Value stream and feedback] Run AT-E3-008 acceptance test validation for Continuous Discovery Process
	@./scripts/validate-at-e3-008.sh --namespace $(NAMESPACE)

validate-at-e3-010: #! [Product research and analytics] Run AT-E3-010 acceptance test validation for Usability Testing Infrastructure
	@./scripts/validate-at-e3-010.sh --namespace $(NAMESPACE)

validate-at-e3-011: #! [Product research and analytics] Run AT-E3-011 acceptance test validation for Product Analytics Platform
	@./scripts/validate-product-analytics.sh --namespace $(NAMESPACE)

validate-at-e3-012: #! [Documentation] Run AT-E3-012 acceptance test validation for Complete Epic 3 Documentation
	@./scripts/validate-at-e3-012.sh --namespace $(NAMESPACE)

validate-epic-3-final: #! [Whole epics] Run comprehensive Epic 3 final validation (AT-E3-008, 010, 011, 012)
	@./scripts/validate-epic-3-final.sh --namespace $(NAMESPACE)

validate-discovery-metrics: #! [Value stream and feedback] Run validation for Discovery Metrics Dashboard (Issue #105)
	@./scripts/validate-discovery-metrics.sh $(NAMESPACE)

clean-local: ## Clean up local K8s deployments
	@kubectl delete namespace $(NAMESPACE) --ignore-not-found=true

# Docker Desktop K8s helpers
k8s-status: ## Check local K8s cluster status
	@kubectl cluster-info
	@kubectl get nodes
	@kubectl get namespaces

k8s-logs: ## Tail logs for component (COMPONENT=backstage)
	@kubectl logs -f -n $(NAMESPACE) -l app=$(COMPONENT) --tail=100

k8s-describe: ## Describe component resources (COMPONENT=backstage)
	@kubectl describe deployment/$(COMPONENT) -n $(NAMESPACE)
	@kubectl describe service/$(COMPONENT) -n $(NAMESPACE)

# ArgoCD helpers
argocd-status: ## Show ArgoCD application status
	@argocd app list
	@argocd app get fawkes-$(ENVIRONMENT)

argocd-sync: ## Force ArgoCD sync
	@argocd app sync fawkes-$(ENVIRONMENT)

argocd-diff: ## Show diff between Git and cluster
	@argocd app diff fawkes-$(ENVIRONMENT)

# Documentation
docs-serve: ## Serve documentation locally
	@mkdocs serve -a localhost:8000

docs-build: ## Build documentation
	@mkdocs build

# Development workflow
dev-loop: dev-up test-live ## Quick development loop: deploy + test

vibe-start: ## Start vibe coding session
	@echo "🚀 Starting Fawkes vibe coding session..."
	@echo "1. Write the acceptance test (see tests/acceptance/README.md)"
	@echo "2. Generate code: Open Copilot Chat (Ctrl+Shift+I)"
	@echo "3. Deploy local: make dev-up"
	@echo "4. Test: make test-live"
	@echo "5. Iterate: Edit → Deploy → Test"
	@echo "6. Sync: make sync ENVIRONMENT=dev"

validate-issue-112: #! [Code quality] Validate Code Quality Standards Documentation (Issue #112)
	@./scripts/validate-issue-112.sh

## Azure Infrastructure Management
.PHONY: azure-init azure-plan azure-apply azure-destroy azure-refresh-kubeconfig azure-clean-rebuild azure-access

azure-init: ## Initialize Terraform for Azure
	@echo "🔧 Initializing Terraform for Azure..."
	@cd infra/azure && terraform init -upgrade

azure-plan: ## Plan Azure infrastructure changes
	@echo "📋 Planning Azure infrastructure changes..."
	@echo "🔐 Setting Azure credentials from az CLI..."
	@cd infra/azure && \
		export ARM_SUBSCRIPTION_ID=$$(az account show --query id -o tsv) && \
		export ARM_TENANT_ID=$$(az account show --query tenantId -o tsv) && \
		echo "✅ Using subscription: $$ARM_SUBSCRIPTION_ID" && \
		terraform plan -out=tfplan

azure-apply: ## Apply Azure infrastructure changes
	@echo "🚀 Applying Azure infrastructure changes..."
	@cd infra/azure && \
		export ARM_SUBSCRIPTION_ID=$$(az account show --query id -o tsv) && \
		export ARM_TENANT_ID=$$(az account show --query tenantId -o tsv) && \
		terraform apply tfplan
	@echo "✅ Changes applied. Refreshing kubeconfig..."
	@sleep 5
	@$(MAKE) azure-refresh-kubeconfig

azure-refresh-kubeconfig: ## Refresh AKS kubeconfig and test connectivity
	@echo "🔑 Refreshing AKS credentials..."
	@az aks get-credentials -g fawkes-rg -n fawkes-dev --overwrite-existing
	@echo "🔐 Converting kubeconfig to azurecli auth..."
	@kubelogin convert-kubeconfig -l azurecli
	@echo "✅ Testing connectivity..."
	@kubectl get nodes -o wide || echo "⚠️  Cluster unreachable - see troubleshooting guide"

azure-destroy: ## Destroy Azure infrastructure (use with caution!)
	@echo "⚠️  WARNING: This will destroy all Azure infrastructure!"
	@echo "⚠️  Press Ctrl+C within 10 seconds to cancel..."
	@sleep 10
	@echo "💥 Destroying infrastructure..."
	@cd infra/azure && \
		export ARM_SUBSCRIPTION_ID=$$(az account show --query id -o tsv) && \
		export ARM_TENANT_ID=$$(az account show --query tenantId -o tsv) && \
		terraform destroy -auto-approve

azure-clean-rebuild: ## Clean rebuild of Azure infrastructure (destroy + recreate)
	@echo "🔄 Starting clean rebuild of Azure infrastructure"
	@echo "⚠️  This will:"
	@echo "   1. Destroy existing cluster"
	@echo "   2. Clean Terraform state"
	@echo "   3. Reinitialize providers"
	@echo "   4. Create new public cluster with IPv4 access"
	@echo "   5. Test connectivity"
	@echo ""
	@echo "⚠️  Press Ctrl+C within 10 seconds to cancel..."
	@sleep 10
	@echo ""
	@echo "Step 1/5: Destroying existing infrastructure..."
	@$(MAKE) azure-destroy || echo "Destroy failed or nothing to destroy"
	@echo ""
	@echo "Step 2/5: Cleaning Terraform state..."
	@cd infra/azure && rm -rf .terraform .terraform.lock.hcl terraform.tfstate.backup
	@echo "✅ State cleaned"
	@echo ""
	@echo "Step 3/5: Reinitializing Terraform..."
	@$(MAKE) azure-init
	@echo ""
	@echo "Step 4/5: Planning new infrastructure..."
	@$(MAKE) azure-plan
	@echo ""
	@echo "Step 5/5: Applying new infrastructure (this takes ~15-20 minutes)..."
	@$(MAKE) azure-apply
	@echo ""
	@echo "════════════════════════════════════════════════════════════════"
	@echo "✅ Clean rebuild complete!"
	@echo "════════════════════════════════════════════════════════════════"
	@kubectl get nodes -o wide

azure-access: ## Show access information for Azure cluster and services
	@./scripts/access-summary.sh azure

## Platform Access Management
.PHONY: access access-argocd access-backstage access-grafana

access: ## Show access information for all platform services
	@./scripts/access-summary.sh

access-argocd: ## Show ArgoCD access information and open port-forward
	@./scripts/access-summary.sh argocd

access-backstage: ## Show Backstage access information and open port-forward
	@./scripts/access-summary.sh backstage

access-grafana: ## Show Grafana access information and open port-forward
	@./scripts/access-summary.sh grafana

## Dojo Lab Validation
.PHONY: dojo-validate

BELT ?= white
MODULE ?= 01
LAB ?= 01

dojo-validate: ## Run dojo lab validation (BELT=white MODULE=01 LAB=01)
	@bash "docs/dojo/$${BELT}-belt/module-$${MODULE}-what-is-idp/lab-$${LAB}/validate.sh"

doctor: ## Are this clone's checks actually running? (hooks installed, tools, stamps, CI parity)
	@bash scripts/shift-left.sh doctor

hooks-env: ## Build the shared venv the hooks need (pytest, PyYAML, pinned mkdocs); eval "$(scripts/hooks-env.sh --print-path)"
	@bash scripts/hooks-env.sh

hooks-doctor: ## Hooks installed and pinned? Prints the stage and CI check of every hook (#2730)
	@bash scripts/hooks-doctor.sh

# Journey-named targets, included last so `make` alone still runs help.
include journeys.mk
