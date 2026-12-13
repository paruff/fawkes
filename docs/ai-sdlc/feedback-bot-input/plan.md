# Plan: the feedback bot reads its input correctly (#2872, #2873)

- **#2873:** `text` defaults to `""`, so a bare `/feedback` (Mattermost sends `text=`) reaches the help branch instead of
  failing validation with 422.
- **#2872:** categories match whole words (a plural counts), so "ui" no longer matches inside "builds"; "would be
  great" and "would love" mark a feature request.

One kept example changes: "The deployment fails with error 500" is now Bug ("fails", "error") rather than CI/CD, which
it only won by counting "deploy" inside "deployment". The original feature accepted either.

Not changed: the feedback service still drops the bot's `metadata` (noted on #2872).

## Verification Strategy

- Red: with both `@known-gap` tags removed, the three pinned scenarios failed.
- Green: service suite `20 passed`.
