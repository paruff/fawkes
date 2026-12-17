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
GP_APP_REPO="${GP_APP_REPO:-paruff/${GOLDEN_PATH_SERVICE}}"
GP_GITOPS_REPO="${GP_GITOPS_REPO:-paruff/${GOLDEN_PATH_SERVICE}-gitops}"
GP_IMAGE_REPO="${GP_IMAGE_REPO:-ghcr.io/paruff/${GOLDEN_PATH_SERVICE}}"
