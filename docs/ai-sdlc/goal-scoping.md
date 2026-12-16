# Scope a session goal to what an agent can finish

A session goal (`/goal`) ends the session when its condition is met. If part of the condition needs a
person or the clock, the goal can never be met in the session, and the agent answers the same stop
check again and again. This happened on #1805 on 2026-12-16: about 25 identical replies.

## Rule

A goal names **one outcome the agent can finish alone**: a PR open and green, an issue's checklist
done, a test red then green. Criteria that need the owner (a merge, an OAuth app, a screenshot) or a
time (a scheduled run) go in a **Waiting on** list on the issue, not in the goal.

## Handoff template

Post this as a comment on the issue when a session ends:

```markdown
## Session end, resume here (YYYY-MM-DD)

**Done and verified**: what is merged or live, each with a link.
**Waiting on the owner or the clock**: numbered, with the date or the exact action.
**Do not do**: anything that looks ready but is not (for example a draft PR that must not merge yet).
**Gotchas**: what cost time.
```

Then point the memory note at that comment.

## How the agent answers a stop check it cannot satisfy

Once, with the Waiting on list. It does not repeat the list on later checks, and it does not claim
a criterion passed without evidence on the issue.
