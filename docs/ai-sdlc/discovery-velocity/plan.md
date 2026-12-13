# Plan: discovery velocity is calculated (#2867)

When a team performance record arrives without `discovery_velocity`, the service sets it to insights per week over
the record's period (8 insights over 4 weeks = 2.0). A value the caller sends is kept. A period of zero length leaves
it empty.

Not derived: `avg_time_to_validation_days` and `avg_time_to_ship_days` stay as the caller sends them, because insights
and features carry no team to aggregate by.

## Verification Strategy

- Red: with `@known-gap-2867` removed, the velocity scenario failed (`None == 2`).
- Green: service suite `11 passed`.
