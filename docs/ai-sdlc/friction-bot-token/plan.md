# Plan: the friction bot requires a Mattermost slash command token

The same fix as the feedback bot (#2957). The Mattermost slash command skipped its token check when `BOT_TOKEN` was
empty, and the manifest ships it empty.

- With no token configured, the bot answers 503 and logs nothing to the Insights API.
- A wrong or missing token still gets 403. A non-ASCII token now gets 403 too, instead of crashing the handler.

Not changed: the other routes, and `secret.yaml` still holds an empty token. The manifests are in
`platform/apps-deferred`, so the bot is not deployed. Before it is, the Mattermost token goes into OpenBao.

## Verification Strategy

- Red: the three "no token configured" cases got 200 instead of 503, and the non-ASCII token raised `TypeError`.
- Green: service suite `15 passed`.
