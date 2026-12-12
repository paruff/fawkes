.PHONY: pre-commit-setup pre-commit-run validate help

help: ## Show this help message
	@grep -E '^[a-zA-Z0-9_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2}'

# Keep equal to the pin in fawkes' requirements-dev.txt (tests/unit/test_pre_commit_setup.py).
PRE_COMMIT_VERSION ?= 4.7.0

pre-commit-setup: ## Install the pinned pre-commit (uv, Python 3.14) and the git hooks
	@if command -v uv > /dev/null; then \
	  uv tool install --python 3.14 "pre-commit==$(PRE_COMMIT_VERSION)"; \
	else \
	  python3 -m pip install --user "pre-commit==$(PRE_COMMIT_VERSION)"; \
	fi
	@command -v pre-commit > /dev/null || echo "⚠️  pre-commit is not on PATH; add \$$HOME/.local/bin to PATH in ~/.zprofile"
	@PATH="$$HOME/.local/bin:$$(python3 -m site --user-base)/bin:$$PATH" pre-commit install
	@echo "✅ Pre-commit hooks installed"

pre-commit-run: ## Run all pre-commit hooks
	@pre-commit run --all-files

validate: pre-commit-run ## Validate all files (alias for pre-commit-run)
