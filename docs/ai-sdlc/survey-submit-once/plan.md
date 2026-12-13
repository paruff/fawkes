# Plan: one pulse response per token, and a required body (#2923)

`submit_survey` read the recipient, checked `responded_at`, then wrote — with no lock, twelve parallel
submits all passed the check and each incremented `total_responses`. It also declared
`response: PulseSurveyResponse = None`, so a body-less POST hit `response.model_dump()` and returned
500.

The recipient query is now `select(SurveyRecipient).where(token == token).with_for_update()`, so a
second submit waits for the first transaction and then sees `responded_at` set, and gets the same 400
"Survey already completed". The body parameter lost its default, which makes it required (Pydantic
answers 422) and forces `token` to be keyword-only — hence the leading `*`. Status codes, the models
and every other handler are unchanged, and `space_metrics_client.submit_pulse_survey` is still called
once, after the commit.

## Verification Strategy

```bash
cd services/devex-survey-automation && uv run --no-project --python 3.13 \
  --with-requirements requirements.txt --with-requirements requirements-dev.txt \
  python -m pytest -q tests
```

- Red first: `tests/acceptance/test_survey_submit.py` (supplied unchanged) fails on `main` —
  `assert 500 == 422` for a missing body, and twelve parallel submits return twelve 200s
  (`At index 1 diff: 200 != 400`).
- After the change: `34 passed, 2 xfailed` (the two xfails are the known gap #2878, as the contract
  says to expect). The parallel test was run twice more on its own: `2 passed` each time — Docker
  was available, so the stop rule about a missing Docker did not fire.
