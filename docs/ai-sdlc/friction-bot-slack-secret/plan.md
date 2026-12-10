# Plan: the friction bot requires a Slack signing secret

The Slack half of the Mattermost fix (#2958). With `SLACK_SIGNING_SECRET` empty, the bot skipped the signature check.
The README documented that for local development, and the manifest ships the secret empty.

- With no secret configured, the bot answers Slack with 503 and logs nothing to the Insights API.
- A missing or wrong signature still gets 401. A non-ASCII signature or a non-UTF-8 body now gets 401 too, instead of
  crashing the handler.
- To run the Slack command locally, set any secret and sign the request with it.

Not changed: `/health`, which must answer with no secrets set (`idp-e2e-tests.yml`), and the Mattermost command.

## Verification Strategy

- Red: the two "no secret configured" cases got 200 instead of 503, the signature check accepted an empty secret, and
  the non-ASCII and non-UTF-8 cases raised.
- Green: service suite `21 passed`.
