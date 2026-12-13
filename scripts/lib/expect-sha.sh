#!/usr/bin/env bash
# Shared by the golden-path verification planes (#3057): --expect-sha takes a commit SHA.
# The pipeline tags images and names its GitHub Deployment with the first 7 characters, so that is
# what every plane compares.

# normalize_expect_sha VALUE: print the first 7 characters, lower-cased, of a 7-40 character hex SHA.
# Returns 1 for anything else.
normalize_expect_sha() {
  local value="${1:-}"
  if [[ ! "$value" =~ ^[0-9a-fA-F]{7,40}$ ]]; then
    return 1
  fi
  value="${value:0:7}"
  printf '%s\n' "$(printf '%s' "$value" | tr '[:upper:]' '[:lower:]')"
}
