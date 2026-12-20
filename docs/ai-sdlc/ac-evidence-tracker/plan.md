# Plan: one place for AC-BETA evidence, and a rule for scoping goals (#3172, items A and B)

On 2026-12-16 the owner asked why none of AC-BETA-01 to 07 had passed, and four plans had cited
AC-BETA-02/03 where the spec says 01/04 (fixed in #3165). Nothing showed which criterion had which
evidence. A session goal covering a whole epic also repeated one answer about 25 times.

- `docs/ai-sdlc/client-scale-delivery/evidence.md`: a table with one row per criterion in the spec:
  status, evidence link, and what it waits on. Every row is Not passed today, which is what the
  issues show.
- `tests/unit/test_ac_beta_evidence_tracker.py`: the tracker has exactly the spec's seven rows with
  the spec's titles; a status is Passed or Not passed; a Passed row links evidence; no plan under
  `docs/ai-sdlc/` cites a criterion that is not in the spec. It cannot tell whether a plan cites the
  right criterion; a reviewer still checks that.
- `docs/ai-sdlc/goal-scoping.md`: goals name one outcome an agent can finish; owner-gated and
  time-gated criteria go in a Waiting on list; handoff comment template. `AGENTS.md` is not changed:
  that needs a maintainer decision.

## Verification Strategy

```bash
uv run pytest tests/unit/test_ac_beta_evidence_tracker.py -q
```

- Red first: 4 of 6 tests failed on `main` because `evidence.md` did not exist.
- Green: all 6 pass.
- Check the table by hand against #1805's status comment: all seven rows read Not passed.
