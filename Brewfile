# Homebrew Bundle — local dev tooling
# NOTE ON DETERMINISM: Homebrew does not support version pinning for most
# formulae (only a few versioned formulae exist: node@24, python@3.13).
# The remaining tools below resolve to latest-stable at `brew bundle` time.
# Full deterministic local toolchains live in the Nix dev shell (see
# scripts/tools-install.sh) — infra/nix/flake.nix is a tracked follow-up.
# Keep the python major/minor aligned with CI (setup-python uses 3.13).
brew "git"
brew "jq"
brew "yq"
brew "node@24"          # pinned versioned formula (LTS 24)
brew "python@3.13"      # pinned versioned formula (matches CI 3.13)
brew "terraform"        # floats to latest-stable (no versioned formula)
brew "tflint"
brew "terraform-docs"
brew "tfsec"
brew "helm"             # floats on the v4 line, like CI (tests/unit/test_helm_cli_major.py)
brew "kubectl"
brew "kustomize"
brew "kubeconform"
brew "minikube"
brew "kind"
brew "gitleaks"
brew "trivy"
brew "argocd"
cask "docker"        # Docker Desktop (provides Docker engine and CLI)
