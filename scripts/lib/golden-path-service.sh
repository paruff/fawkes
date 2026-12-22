#!/bin/bash
# Which golden path a validate-golden-path-*.sh plane checks (#2992).
#
# Sourced by the planes. GOLDEN_PATH_SERVICE names the service; every other name is derived from it, so
# golden-path-verification can run the same planes for python-, java- and nodejs-fawkes-path. With nothing set
# it is python-fawkes-path, so a run that does not know about this variable behaves as it always did.
# A plane that needs a different value still takes its own override (GITOPS_REPO, APP_REPO, ROLLOUT_NAME ...).
#
# shellcheck shell=bash

GOLDEN_PATH_SERVICE="${GOLDEN_PATH_SERVICE:-python-fawkes-path}"
GP_APP_REPO="${GP_APP_REPO:-uFawkes/${GOLDEN_PATH_SERVICE}}"
GP_GITOPS_REPO="${GP_GITOPS_REPO:-uFawkes/${GOLDEN_PATH_SERVICE}-gitops}"
GP_IMAGE_REPO="${GP_IMAGE_REPO:-ghcr.io/paruff/${GOLDEN_PATH_SERVICE}}"
# Every language shares one Pipeline; its lint task is lint-and-test (python) or lint-and-test-<language>.
GP_PIPELINE_NAME="${GP_PIPELINE_NAME:-python-fawkes-path-pipeline}"
GP_LANGUAGE="${GOLDEN_PATH_SERVICE%%-*}"
if [ "$GP_LANGUAGE" = "python" ]; then GP_LINT_TASK="lint-and-test"; else GP_LINT_TASK="lint-and-test-${GP_LANGUAGE}"; fi
# Platform services (dora-metrics, smart-alerting, Tekton) are checked once, by the default service's run.
GP_IS_DEFAULT_SERVICE=false
# An if, not `[ ] && ...`: the planes run under set -e, and a false test as the last command would fail the source.
if [ "$GOLDEN_PATH_SERVICE" = "python-fawkes-path" ]; then GP_IS_DEFAULT_SERVICE=true; fi
