#!/usr/bin/env bash
# Registers the runner on first start, then runs it. Later starts reuse the credentials
# kept in the runner-home volume, so RUNNER_TOKEN is only needed once (it expires in 1 h).
set -euo pipefail
cd /home/runner
if [[ ! -f .runner ]]; then
  : "${RUNNER_TOKEN:?first start needs RUNNER_TOKEN, see README.md}"
  ./config.sh --unattended --replace \
    --url "${REPO_URL:?}" --token "$RUNNER_TOKEN" \
    --name "${RUNNER_NAME:-nas}" --labels fawkes-lan
fi
exec ./run.sh
