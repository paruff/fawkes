# Journey-named targets (docs/ai-sdlc/journey-names/plan.md): each names who runs it and what they get, and runs the
# older target it replaces. The older names keep working until they are retired.

# Contributor: set up a clone and check a change
.PHONY: setup-my-clone check-my-setup explain-my-hooks check-my-tools check-my-change fix-formatting check-formatting \
	test-fast check-infra check-policies preview-docs
setup-my-clone: pre-commit-setup ## [contributor] Install the pinned hooks in this clone
check-my-setup: doctor ## [contributor] Are this clone's checks really running?
explain-my-hooks: hooks-doctor ## [contributor] Which hook runs where, and its CI check
check-my-tools: check-deps ## [contributor] Name any missing local tools
check-my-change: validate ## [contributor] Every pre-commit hook on all files, no cluster
fix-formatting: format ## [contributor] Format the files
check-formatting: format-check ## [contributor] Fail if anything needs formatting
test-fast: test-unit ## [contributor] Unit tests, in seconds
check-infra: test-infra ## [contributor] IaC and manifest gates, no cluster
check-policies: test-policies ## [contributor] Kyverno policy tests, no cluster
preview-docs: docs-serve ## [contributor] The docs site on localhost

# Operator: start, reach, watch and prove a platform
.PHONY: start-local-platform show-local-platform stop-local-platform plan-azure-platform build-azure-platform \
	connect-to-azure-platform open-portals open-argocd open-backstage open-grafana show-deployments show-drift \
	deploy-from-git check-lan-health prove-release-on-lan prove-release-nightly
start-local-platform: dev-up ## [operator] A local Fawkes on k3d
show-local-platform: dev-status ## [operator] The local platform's URLs and sign-in details
stop-local-platform: dev-down ## [operator] Remove the local k3d cluster
plan-azure-platform: azure-plan ## [operator] What Terraform would change on Azure
build-azure-platform: azure-apply ## [operator] Apply the AKS platform
connect-to-azure-platform: azure-refresh-kubeconfig ## [operator] A working kubeconfig for AKS
open-portals: access ## [operator] Sign-in details for every platform tool
open-argocd: access-argocd ## [operator] Port-forward and sign-in details for Argo CD
open-backstage: access-backstage ## [operator] Port-forward and sign-in details for Backstage
open-grafana: access-grafana ## [operator] Port-forward and sign-in details for Grafana
show-deployments: argocd-status ## [operator] What Argo CD runs
show-drift: argocd-diff ## [operator] What differs between Git and the cluster
deploy-from-git: argocd-sync ## [operator] Sync the cluster to Git now
check-lan-health: check-lan-cluster ## [operator] Is the LAN k3s healthy, degraded or unreachable?
prove-release-on-lan: test-live-lan ## [operator] The release gate on the LAN k3s
prove-release-nightly: test-full ## [operator] The nightly gate

# Operator: prove a member journey works
.PHONY: prove-sign-in prove-portal prove-scaffold-to-metrics prove-golden-path prove-security-checks \
	prove-observability prove-gitops prove-cluster prove-registry
prove-sign-in: validate-at-beta-04 ## [member journey] Members can sign in
prove-portal: validate-plane-portal ## [member journey] One front door: Backstage works
prove-scaffold-to-metrics: test-e2e-integration ## [member journey] Scaffold, deploy, see metrics
prove-golden-path: validate-plane-platform-e2e ## [member journey] A golden path works end to end
prove-security-checks: validate-plane-devsecops ## [member journey] Security checks run on my code
prove-observability: validate-plane-observability ## [member journey] I can see how my service runs
prove-gitops: validate-plane-gitops ## [member journey] Argo CD deploys from Git
prove-cluster: validate-plane-cluster ## [member journey] The cluster under every journey works
prove-registry: validate-plane-registry ## [member journey] Images push and pull (REGISTRY=...)
