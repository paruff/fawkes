# Plan: a scaffolder-only service token for the verifier

Part of Goal 5 of [client-scale-delivery](../client-scale-delivery/plan.md), #2354. Backstage returns 401
to anonymous callers and sign-in is #2190, so the verifier needs a credential to run one template.

## Approach

A second static `externalAccess` token, limited to the `scaffolder` plugin. Its value lives in OpenBao
and reaches Backstage through External Secrets; Git holds no value. The catalog-read-only plane token is unchanged.

## Verification Strategy

- `pytest tests/unit/test_backstage_scaffolder_token.py tests/unit/test_backstage_plane_token.py tests/unit/test_openbao_secrets.py`.
- After merge and sync: the scaffolder API accepts the token, and the catalog API refuses it with a 403.
- Removal of the token when #2190 lands is tracked on #2190.
