# Plan: unused state account, and honest backup claims

From the repository audit of 2026-11-28 (findings 3 and 13).

## Approach

- Delete the second "state" storage account; state lives in the account named
  in `backend.tf`.
- Keep `backup.tf` (owner's decision), say plainly that nothing is enrolled
  (KL-22), and require a real alert address.

## Verification Strategy

- `pytest tests/unit/test_azure_unused_and_backups.py`.
- Read-only `terraform plan` on the live state: 2 destroys, the unused account
  and its container.
