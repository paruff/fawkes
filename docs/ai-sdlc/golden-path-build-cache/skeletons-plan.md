# Skeleton pipelines: no Kaniko layer cache (#2951, PR 2)

PR 1 (plan.md) removed `--cache=true` from the golden-path pipeline. The Java, Node.js and Python
skeleton `tekton-pipeline.yaml` files carried the same flag, so scaffolded services would hit the
same stale-OS-layer failure. This removes it from all three.

## Verification Strategy

`tests/unit/test_skeleton_build_cache.py` failed on `main` for all three skeletons and passes
after the change. No service Dockerfile or Kaniko image changes.
