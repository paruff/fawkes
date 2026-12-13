# Plan: customer-advisory-board stays Gherkin, checking the documents people rely on

KL-19, paruff/fawkes#2712. The old feature (22 scenarios, `customer_advisory_board_steps.py` at 1236 lines) searched the
CAB documents for keywords such as "diversity" or "swag". Rewording a sentence failed it; deleting a commitment that kept
one of those words did not. Its first step also asserted `docs/GOVERNACE.md` exists, a file that never existed, so it
could not have passed; it was never run in CI.

The documents are repository files, so it becomes a config-only feature in `tests/unit/acceptance/` (run by the unit
job), with four scenarios:

- the charter has the sections a prospective member needs (composition, membership, cadence, feedback, channels,
  confidentiality, recognition, success metrics);
- it states the commitments people plan around: 5-7 members, quarterly 2-hour meetings, the private
  `#cab-advisory-board` channel;
- it links to the nomination template, meeting agenda, feedback form and welcome packet;
- every relative link in the charter, member directory, templates, welcome packet and how-to guide resolves (code
  blocks and HTML comments, such as the member profile template, are skipped).

Docs fixed so the last two pass (they failed first): the charter named its templates as code paths instead of linking
them, and it, the welcome packet and the MkDocs nav pointed at `GOVERNACE.md` instead of `GOVERNANCE.md`.

Not ported: keyword checks for prose (recognition perks, onboarding checklist items, agenda wording); the "active users"
and "team capacity" background steps, which checked nothing.

## Verification Strategy

- Red first: the template-link and link scenarios failed on the unfixed docs, then passed after the fixes (`4 passed`).
- Red: renaming the Recognition heading, changing the size to 5-9 and breaking the welcome packet's Charter link each
  failed its scenario. All restored.
