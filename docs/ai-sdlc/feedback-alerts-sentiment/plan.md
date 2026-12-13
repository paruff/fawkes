# Plan: urgent feedback alerts the team, and sentiment is exported (#2870, #2871)

- **#2870:** each submission is scored with the triage's `calculate_priority_score`, and `notify_high_priority_feedback`
  (which already sends only P0/P1, and only with notifications enabled) runs as a background task. Before, nothing
  called it, so an urgent bug waited for the next automation run.
- **#2871:** `update_sentiment_metrics` averages `sentiment_compound`, the column the table has, instead of the missing
  `sentiment_score`, so `feedback_sentiment_score` is exported.

## Verification Strategy

- Red: with both `@known-gap` tags removed, their two scenarios failed.
- Green: service suite `91 passed`, including a new scenario that a 5-star "lovely docs" submission posts nothing.
