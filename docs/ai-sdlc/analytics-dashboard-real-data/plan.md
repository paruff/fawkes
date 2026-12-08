# Plan: the analytics dashboard shows real data or says it can't (#2857)

The three `@known-gap-2857` scenarios (#2858) become passing scenarios:

- **Outages:** any failure reaching Plausible or the experimentation service raises `UpstreamUnavailable`, which the app
  maps to 503 naming the source. The hard-coded "development" numbers are gone, as are the per-endpoint
  `except Exception -> 500` wrappers that put error text in responses.
- **Plausible's real API:** the service now calls the Stats API v1 as documented (`site_id`, `metrics`; aggregate
  values wrapped in `{"value": ...}`; flat breakdown lists), with an optional Bearer API key. The fake in the scenarios
  now answers in that shape, and the usage scenario failed against the old code (`1250` sample visitors), showing it
  had never read real Plausible data.
- **Experiments:** read from the experimentation service's `{"experiments": [...]}` listing, with each experiment's
  `/stats` (404 = not enough data yet: variants shown with zero counts).
- **Feature adoption:** the share of visitors who completed each Plausible goal (`event:goal` breakdown).

Still sample data (left open on #2857): user segments, funnels and the usage time series. Deploying needs
`PLAUSIBLE_API_KEY` from OpenBao when the app is promoted.

## Verification Strategy

- Red: with the tags removed and the fakes in the real shapes, 4 scenarios failed (sample numbers, 200 instead of 503,
  500 on real experiments, 5 constant features).
- Green: `7 passed` (two new scenarios: adoption arithmetic, experiment stats).
- Red after: dropping the `x100` in adoption, dropping `bounce_rate` and ignoring the stats per variant each failed
  its scenario. All restored.
