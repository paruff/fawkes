# Plan: one script to wait on a PipelineRun (#2354)

During #2354 every PipelineRun wait was a hand-written poll loop. Two of them backgrounded
themselves and reported "completed" at once; foreground `sleep` is blocked by the harness.
`scripts/watch-pipelinerun.sh NAME` polls until the run finishes, prints the result and one line per
task, and shows the last log lines of any failed task. Run it with `run_in_background`.

## Verification Strategy

- `tests/unit/test_watch_pipelinerun.py` runs the script against a stub `kubectl`: success (exit 0), failure with the failing log (exit 1), timeout (exit 3), usage error (exit 2). Red before the script existed, green after.
- shellcheck and shfmt run through pre-commit.
- Live use: it reported run `c9ph4` of scaffold-check-fawkes-path the same way when done by hand.
