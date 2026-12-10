# Plan: the feedback bot requires a slash command token

The slash command skipped its token check when `BOT_TOKEN` was empty, and the manifest ships it empty.

- With no token configured, the bot answers 503 and submits nothing.
- A configured token is compared in constant time. A wrong or missing one still gets the "Invalid token" reply with
  HTTP 200, so the user sees it in Mattermost.
- `FEEDBACK_API_TOKEN` is removed from the bot and its manifests: nothing used it.

Not changed: `secret.yaml` still holds an empty token. Once Mattermost issues one, it goes into OpenBao with
`scripts/put-secret.sh` and an ExternalSecret replaces `secret.yaml`.

## Verification Strategy

- Red: the "refuses commands until a token is configured" scenario failed, because the bot answered 200.
- Green: service suite `22 passed`, covering no token configured and a missing, wrong and correct token.
- `kubectl kustomize platform/apps/feedback-bot` renders, and `kubeconform` finds no invalid resource.
