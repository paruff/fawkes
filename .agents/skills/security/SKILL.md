---
name: security
description: Fix, harden or review a change touching secrets, auth, RBAC, IAM, network policy, crypto, containers or dependencies, and know when a human must review it
license: MIT
compatibility: Claude Code, GitHub Copilot, OpenCode, Cursor, Codex, Gemini CLI
metadata:
  author: paruff
  suite: uFawkesAI
when_to_use:
- implementing an issue labeled type-security or comp-security
- a change touching auth, RBAC, secrets, IAM, security groups, network policy or crypto
- hardening a container, manifest or Terraform resource
- reviewing a PR for security issues before merge
when_not_to_use:
- auditing GitHub Actions workflows (use workflow-security-audit)
- verifying OpenBao and ExternalSecret sync (use openbao-secret-sync)
inputs:
  change:
    type: string
    description: the issue, diff or PR being fixed or reviewed
outputs:
  result:
    type: diff
    description: the fix, or a list of findings against the review gates below
  human_review_flag:
    type: boolean
    description: true when the change is security-sensitive and needs manual review
escalation: If a scanner finding looks like a false positive, explain why instead of suppressing it; if the change is security-sensitive, say so in the PR and never merge it yourself
---

# Security — Fawkes

## Process

1. Decide which path the change is on (below): routine fix, or security-sensitive.
2. Make or review the change against the gates in "Review gates".
3. Verify it as in "Verifying a security fix", then run the normal checks (`verify-before-done`).
4. For a security-sensitive change, say so in the PR description and leave the merge to a human.

## Routine fix or security-sensitive?

Most `type-security` issues are mechanical and safe to fix directly: add a
missing `securityContext`, bump a dependency to a patched version, add
encryption or `readOnlyRootFilesystem` to a Terraform or K8s resource. Fix
those like any other issue: root cause, small diff, verify.

A change is security-sensitive, and needs a human in the loop, when it touches:

- Authentication, authorization or RBAC logic
- Secrets, credentials, tokens, or any `ConfigMap`/`Secret` handling
- IAM policies, security groups, network ingress/egress rules
- Cryptographic code (hashing, signing, encryption)
- Anything the issue flags as "inspect before fixing"

For these, still investigate and propose the fix, but call it out as needing
manual review rather than opening it as routine. Any `infra/` change also
needs a second human reviewer (AGENTS.md).

Never widen a `try`/`except` or add a broad handler to make a scanner finding
disappear: that hides the finding instead of fixing it.

## Hardening defaults

Container security context (every pod):

```yaml
securityContext:
  runAsNonRoot: true
  runAsUser: 1000
  readOnlyRootFilesystem: true
  allowPrivilegeEscalation: false
  capabilities: { drop: [ALL] }
```

- Secrets: `secretKeyRef` in K8s, `${{ secrets.X }}` in CI, `sensitive = true`
  in Terraform. Never plaintext.
- RBAC: `Role`, not `ClusterRole`, unless several namespaces need it. No
  wildcard verbs.

Quick checks:

```bash
grep -rn "subprocess.*shell=True\|os\.system\|eval(" services/
grep -rEn "(password|secret|token)\s*=\s*['\"][^'\"]" services/ infra/ platform/
grep -L "runAsNonRoot: true" platform/apps/*/deployment.yaml
```

## Review gates

**Secrets (block on any finding)**

- No hardcoded API keys, tokens or passwords in the diff; no `.env` files,
  private keys, certs or `.p12` files committed
- `.gitignore` covers `.env.*`, `*.pem`, `*.key`, `secrets/`
- `.gitleaks.toml` covers any new secret pattern

**Dependencies**

- Each new dependency pinned to an exact version and justified in the PR
- No known-deprecated packages; new deps appear in the SBOM (Syft)

**Auth**

- New routes have authentication guards; authorization is server-side
- No auth bypasses for test convenience left in production paths

**Data**

- No PII in logs or OTel span attributes (user IDs are fine; names and emails are not)
- Database queries are parameterized

**Platform**

- New container images signed with Cosign
- Kyverno policies satisfied for new Kubernetes resources

| Finding | Fix |
| --- | --- |
| Hardcoded secret | Remove it, rotate the credential, read it from the environment or OpenBao |
| Unpinned action | Pin to a commit SHA |
| Missing auth guard | Add middleware at router level, not per handler |
| PII in logs | Replace with an ID or hash |
| Missing SBOM update | Re-run Syft after the dependency change |

## Verifying a security fix

- CVE or dependency bump: confirm from the advisory that the new version range
  excludes the vulnerable version; don't just bump and assume.
- K8s or Terraform hardening: run `helm template` / `terraform plan` and
  confirm the rendered output has the intended field. A misplaced YAML key
  silently no-ops the fix.
