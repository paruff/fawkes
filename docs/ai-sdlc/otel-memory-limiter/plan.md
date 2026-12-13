# Plan: the collector's memory limiter acts before the kernel (#2720)

The application collector's `memory_limiter` was set to `limit_mib: 800` while its container limit
is `768Mi`, so the kernel killed the pod before the limiter could start refusing data.

`limit_mib` is now `614` and `spike_limit_mib` `154` — 80% and 20% of 768. The container limit,
the pipelines, the resources block and the chart version are untouched. The owner approved this one
manifest edit for these two values on 2026-12-10.

The strict `xfail` on `test_memory_limiter_acts_before_the_container_is_killed` is removed.

## Verification Strategy

```bash
uv run --no-project --python 3.13 --with pytest --with pytest-asyncio --with pyyaml \
  --with jinja2 --with jsonschema python -m pytest -q tests/unit/test_otel_collector_config.py
```

- Red first: marker removed, values untouched → `1 failed, 21 passed` on
  `assert config()["processors"]["memory_limiter"]["limit_mib"] < container_mib` (800 < 768).
- After the change: `22 passed`.
- Rollout evidence (no OOMKills under normal load) is a cluster observation the reviewer makes after
  merge; nothing local can show it.
