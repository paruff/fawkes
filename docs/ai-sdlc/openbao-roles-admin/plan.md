# Plan: change OpenBao roles and policies after first start (#2529)

Decision in ADR-037 (owner, 2026-12-21, option 1). OpenBao applies its `initialize` blocks once and revokes the root
token, so a role added later (such as #2601's per-environment External Secrets roles) never reached a running OpenBao
without a wipe.

Change:

- Self-init (`platform/apps/openbao/openbao-application.yaml`) adds a `roles-admin` policy and Kubernetes auth role,
  bound only to the new service account `openbao/openbao-roles-admin`, token TTL 10 minutes. The policy may create,
  read, update and list `sys/policies/acl/*` and `auth/kubernetes/role/*`, and is denied its own policy and role. It
  grants nothing on `secret/`, mounts or auth methods.
- `scripts/apply-openbao-roles.py` reads the requests of the `initialize "roles"` block from the same Application, the
  one source of the roles, and replays each, except roles-admin's own, as `roles-admin` through `kubectl exec` into
  `openbao-0`, with a 10-minute token passed on stdin as `put-secret.sh` does. `--dry-run` lists the paths.
- The running cluster gets `roles-admin` only from a fresh start, once (ADR-037).

Six files, one over the five-file guideline: the Application, the script, two tests and this plan, plus one narrowed
assertion in `tests/unit/test_openbao_app.py`, which said no policy may grant anything on `sys/`. #2529 itself names
that change: roles-admin's whole purpose is `sys/policies/acl/*`. The narrowed assertion still fails on any other
`sys/` path or a second `sys/policies/acl/*` grant.

## Verification Strategy

- `tests/unit/test_openbao_roles_admin.py`: red before (5 failed), green after (5 passed). It checks that the script
  reads every role and policy in self-init, that roles-admin is bound only to its service account, that its policy
  covers only policies and roles and denies itself, that the script skips roles-admin's own requests and writes only policy and role
  paths, and that each request body is JSON. Negative control: removing the deny on its own role fails it.
- `scripts/apply-openbao-roles.py --dry-run` lists the eight paths it would write.
- Full unit suite passes.
- Not verified: the HCL and the script against a live OpenBao. After the next fresh start, run
  `scripts/apply-openbao-roles.py`, then add a test role in a PR and apply it without a wipe (#2529's live check).
