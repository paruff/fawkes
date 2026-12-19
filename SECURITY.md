# Security Policy — fawkes

## Supported versions

| Version | Supported |
|---|---|
| `main` branch | ✅ Active — patches applied here first |
| Tagged releases | ✅ Critical fixes backported where practical |
| Older releases | ❌ No active support |

We follow [Semantic Versioning](https://semver.org). The first stable release
is `v0.1.0`. Check [CHANGELOG.md](./CHANGELOG.md) for what each release
contains.

---

## Reporting a vulnerability

**Do not open a public GitHub issue for security vulnerabilities.**

Report privately using one of these channels, in order of preference:

1. **GitHub private vulnerability reporting** (preferred):
   [Security → Report a vulnerability](https://github.com/paruff/fawkes/security/advisories/new)
   — this keeps the report confidential until a fix is published.

2. **Email**: Contact the maintainer via the email address on the
   [paruff GitHub profile](https://github.com/paruff). Use the subject line
   `[fawkes] Security report`.

Include in your report:

- Affected component (e.g. Kubernetes manifests, Helm charts, platform services,
  Terraform modules, CI/CD pipelines, secrets management)
- Steps to reproduce or a minimal proof of concept
- Your assessment of severity and impact
- Whether you have already disclosed this elsewhere

---

## Response timeline

| Stage | Target |
|---|---|
| Acknowledgement | Within 72 hours of receipt |
| Initial triage and severity assessment | Within 5 business days |
| Fix or mitigation published | Depends on severity (see below) |
| Public disclosure | After fix is available, coordinated with reporter |

**Severity guidelines:**

- **Critical** (CVSS ≥ 9.0): fix targeted within 7 days
- **High** (CVSS 7.0–8.9): fix targeted within 14 days
- **Medium / Low**: addressed in the next scheduled release

We will credit reporters in the release notes and CHANGELOG unless you
request anonymity.

---

## Scope

This policy covers the fawkes repository and its default configuration.
It does not cover:

- Third-party components (Kubernetes, Helm, Terraform, ArgoCD, Prometheus,
  Grafana, Loki, Tempo, OpenTelemetry, Istio, cert-manager, External Secrets
  Operator, and all upstream dependencies). Report upstream vulnerabilities
  to those projects. We will update pinned versions promptly when upstream
  patches are available.
- Deployments where users have modified the default configuration.
- The broader [uFawkes suite](https://github.com/paruff) — each repo has its
  own security policy.

---

## Security design notes

These are known constraints in this release. They are documented here rather
than treated as vulnerabilities:

**Multi-tenant Kubernetes platform.** fawkes implements isolation via
namespaces, NetworkPolicies, and RBAC. Review tenant isolation if your
threat model requires stronger guarantees.

**Secrets management.** Secrets are managed via External Secrets Operator
with external secret stores (AWS Secrets Manager, Vault, etc.). The default
configuration uses placeholder secrets — replace before production use.

**ArgoCD and GitOps.** ArgoCD manages cluster state from Git. Ensure Git
repository and ArgoCD access controls are properly configured. ArgoCD admin
access should be tightly controlled.

**Network policies.** Default deny NetworkPolicies are applied; egress
requires explicit allow-lists. Verify policies match your threat model.

**Image supply chain.** Container images are built via CI and pushed to
GHCR. Image signatures and SBOMs are generated; verify before deployment.

**Credential boundaries.** The `.env` / `.env.example` pattern defines
credential boundaries. Never commit populated `.env` files; replace every
default before deploying. `make validate-cluster` runs the local-dev validation
script (BDD acceptance plus Kyverno policy checks) before anything is
applied to a cluster.

**No TLS in default development configuration.** Inter-service mTLS is
enabled via Istio in production profiles only. Configure TLS before
exposing any service outside the cluster.

---

## Dependency management

Go module versions are pinned in `go.sum`. GitHub Actions in CI are
pinned to full commit SHAs rather than mutable tags. We review upstream release notes for security advisories and
update pinned versions as part of each release cycle. If a critical upstream
vulnerability is published between releases, we will cut a patch release.

To check for outdated dependencies:

```bash
go list -m -u all
helm dependency list charts/*
docker compose pull --dry-run
```

---

## Accepted container findings

The golden path's image scan (`scan-image` in
`platform/apps/tekton/golden-path-pipeline.yaml`) skips only the findings
listed here. Each one names a single package version and has a date, after
which the scan fails on it again.

### CVE-2025-47273

- **Severity**: HIGH
- **Package**: setuptools 70.3.0, bundled inside pip 26.3 (`pip/_vendor`)
- **Affected image**: ghcr.io/paruff/python-fawkes-path (Paketo Buildpacks build)
- **Status**: Accepted risk
- **Justification**: pip vendors only `pkg_resources` from setuptools 70.3.0. The flaw is in setuptools' `package_index` (`PackageIndex`), which pip does not ship. The image's own setuptools is 84.2.1 and scans clean. pip's main branch still vendors 70.3.0, so no upstream fix date is known.
- **Approved By**: Phil Ruff (maintainer), 2026-12-18
- **Review Date**: 2026-12-18
- **Next Review**: 2027-03-31

### CVE-2026-140118, CVE-2026-140119, CVE-2026-140229, CVE-2026-140230, CVE-2026-140231, CVE-2026-140234, CVE-2026-140235, CVE-2026-140236, CVE-2026-140238, CVE-2026-140239, CVE-2026-140240, CVE-2026-140241, CVE-2026-140242, CVE-2026-140244, CVE-2026-140245, CVE-2026-140246, CVE-2026-140247, CVE-2026-140248, CVE-2026-140249, CVE-2026-140250, CVE-2026-140251, CVE-2026-140252

- **Severity**: HIGH (22 findings)
- **Package**: tar 7.5.22, bundled inside the npm that ships with Node.js 24 (Paketo node-engine 9.0.0 layer)
- **Affected image**: ghcr.io/paruff/nodejs-fawkes-path (Paketo Buildpacks build, builder 0.0.249)
- **Status**: Accepted risk
- **Justification**: The image starts the app through Paketo npm-start's start script, from package.json's `node src/index.js`, so npm, and the tar inside it, runs only at build time. Fixed in tar 7.5.24 and 8.0.0; needs a Node.js release whose npm bundles the fix, in a later Paketo builder.
- **Approved By**: Phil Ruff (maintainer), 2026-12-18
- **Review Date**: 2026-12-18
- **Next Review**: 2027-01-31

### CVE-2026-97044, CVE-2026-97047

- **Severity**: HIGH (2 findings)
- **Package**: golang.org/x/net v0.63.0, in Paketo npm-install 2.4.1's `exec.d/0-setup-symlinks` helper and Paketo jvm-vendors 1.3.0's `helper`
- **Affected images**: ghcr.io/paruff/nodejs-fawkes-path and ghcr.io/paruff/java-fawkes-path (Paketo Buildpacks build, builder 0.0.249)
- **Status**: Accepted risk
- **Justification**: Both helpers run at container start, the Node.js one to link `node_modules` and the Java one to set up the JVM; the flaws are in HTTP request handling. The Java image was scanned on 2026-12-19 and had no other high or critical finding. Fixed in x/net 0.64.0; needs a later npm-install buildpack in a Paketo builder. Builder 0.0.249 was the newest on 2026-12-18.
- **Approved By**: Phil Ruff (maintainer), 2026-12-18
- **Review Date**: 2026-12-18
- **Next Review**: 2027-01-31

---

## AI-generated code policy

See [AI_STANCE.md](./AI_STANCE.md). AI-generated Kubernetes manifests,
Terraform modules, Helm templates, and CI/CD pipelines require human review
before merge — misconfigured infrastructure has real production impact.
