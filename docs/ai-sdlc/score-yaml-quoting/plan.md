# Plan: SCORE-generated manifests keep names as strings

The property test `test_deployment_renders_valid_yaml_matching_the_spec` found that a workload named `no` renders
`name: no`, which YAML 1.1 reads as `false`; `yes`, `on`, `off`, `true` and `null` behave the same. Every standalone
string value in `charts/score-transformer/templates/*.j2` (names, namespace, labels, hosts, paths, PVC fields) is now
rendered with Jinja's `tojson`, a double-quoted string that YAML parses as-is. Values built by concatenation
(`{{ app_name }}-{{ name }}`) were already strings and are unchanged.

## Verification Strategy

- Red: with `@example(name="no", team="yes")` pinned, the old templates fail (`False == 'no'`).
- Green: `9 passed` in `tests/unit/test_score_generator.py`.
