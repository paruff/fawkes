# Plan: drop the dead `vault` exclusion from the non-root policy (#3398 follow-up)

`require-run-as-non-root` in `platform/policies/mandatory-security.yaml` (Enforce) exempted the
namespaces `kube-system`, `kube-public`, `kube-node-lease`, `kyverno` and `vault`. Vault was never
deployed and OpenBao runs in `openbao` (ADR-037), so nothing creates `vault`. The entry would only
exempt a tenant namespace that happens to be called `vault` from the non-root rule. The owner asked
on 2026-12-23 to align it with today's OpenBao.

- Remove `vault` from the exclude list. `openbao` is not added: the OpenBao chart (0.30.8) runs the
  server pod with `runAsNonRoot: true`, `runAsUser: 100` by default, and
  `platform/apps/openbao/openbao-application.yaml` does not override its security context, so
  OpenBao already passes the rule.
- `docs/reference/policies/kyverno-policy-list.md` drops `vault` from its list of excluded namespaces.
- A unit test in `tests/unit/test_no_vault.py` fails if any policy under `platform/policies/` lists
  `vault` as an exclude-list item.

Not in this PR: `platform/apps-deferred/` (not deployed), and the Vault agent annotations in
`mutation-policies.yaml`, already left as their own change by the kyverno-generate-scope plan.

## Verification Strategy

```bash
python -m pytest -q tests/unit/test_no_vault.py
```

- Red first: the new test failed on `main` with `['mandatory-security.yaml']`.
- Green: 5 passed.
- OpenBao's default pod security context read from the openbao-helm chart at tag `openbao-0.30.8`
  (`values.yaml` and `templates/_helpers.tpl`).
- Not run: `kyverno test tests/kyverno` (the Kyverno CLI is not installed in this session; no
  existing Kyverno test uses a `vault` namespace) and nothing on a cluster.
