#!/bin/bash

set -euo pipefail
# Test script to verify secrets scanning integration
# This script validates that the configuration is correct

echo "=========================================="
echo "Fawkes Secrets Scanning Integration Test"
echo "=========================================="
echo ""

# Colors for output
GREEN='\033[0;32m'
RED='\033[0;31m'
YELLOW='\033[1;33m'
NC='\033[0m' # No Color

# Test counter
TESTS_PASSED=0
TESTS_FAILED=0

# Test function
test_check() {
  local test_name=$1
  local test_command=$2

  echo -n "Testing: $test_name ... "

  if eval "$test_command" > /dev/null 2>&1; then
    echo -e "${GREEN}PASS${NC}"
    TESTS_PASSED=$((TESTS_PASSED + 1))
    return 0
  else
    echo -e "${RED}FAIL${NC}"
    TESTS_FAILED=$((TESTS_FAILED + 1))
    return 0
  fi
}

echo "1. Checking Pre-commit Configuration"
echo "-------------------------------------"
test_check "Gitleaks hook exists in .pre-commit-config.yaml" \
  "grep -q 'gitleaks' .pre-commit-config.yaml"

test_check "Gitleaks configuration file exists" \
  "test -f .gitleaks.toml"

test_check "Secrets baseline file exists" \
  "test -f .secrets.baseline"

echo ""
echo "2. Checking Tekton Pipeline Integration"
echo "---------------------------------------"
test_check "Golden Path pipeline has a secrets-scan task" \
  "grep -q 'name: secrets-scan' platform/apps/tekton/golden-path-pipeline.yaml"

test_check "Gitleaks runs in the secrets-scan task" \
  "grep -q 'gitleaks' platform/apps/tekton/golden-path-pipeline.yaml"

test_check "Gitleaks fails the task on a finding" \
  "grep -q -- '--exit-code 1' platform/apps/tekton/golden-path-pipeline.yaml"

test_check "build-and-push waits for the secrets scan" \
  "grep -A4 'name: build-and-push' platform/apps/tekton/golden-path-pipeline.yaml | grep -q 'secrets-scan'"

echo ""
echo "3. Checking Documentation"
echo "-------------------------"
test_check "Secrets management guide exists" \
  "test -f docs/how-to/security/secrets-management.md"

test_check "PRE-COMMIT.md mentions Gitleaks" \
  "grep -q 'Gitleaks' docs/PRE-COMMIT.md"

test_check "security.md references secrets scanning" \
  "grep -q 'Automated Secret Detection' docs/security.md"

test_check "README mentions Gitleaks" \
  "grep -q 'Gitleaks' README.md"

echo ""
echo "4. Checking Automated Tests"
echo "----------------------------"
test_check "Secrets scanning wiring test exists" \
  "test -f tests/unit/test_secrets_scanning_wiring.py"

test_check "Tekton pipeline secrets scan test exists" \
  "test -f tests/unit/test_pipeline_scans_for_secrets.py"

test_check "Gitleaks configuration test exists" \
  "test -f tests/unit/test_gitleaks_config.py"

echo ""
echo "5. Checking Tekton Pipeline YAML"
echo "---------------------------------"
if python3 -c "import yaml; list(yaml.safe_load_all(open('platform/apps/tekton/golden-path-pipeline.yaml')))"; then
  echo -e "${GREEN}  ✓ platform/apps/tekton/golden-path-pipeline.yaml parses as YAML${NC}"
  TESTS_PASSED=$((TESTS_PASSED + 2))
else
  echo -e "${RED}  ✗ platform/apps/tekton/golden-path-pipeline.yaml is not valid YAML${NC}"
  TESTS_FAILED=$((TESTS_FAILED + 2))
fi

echo ""
echo "=========================================="
echo "Test Results Summary"
echo "=========================================="
echo -e "Tests Passed: ${GREEN}$TESTS_PASSED${NC}"
echo -e "Tests Failed: ${RED}$TESTS_FAILED${NC}"
echo ""

if [ $TESTS_FAILED -eq 0 ]; then
  echo -e "${GREEN}✓ All tests passed! Secrets scanning integration is complete.${NC}"
  echo ""
  echo "Next steps:"
  echo "1. Install pre-commit hooks: make pre-commit-setup"
  echo "2. Test locally: pre-commit run gitleaks --all-files"
  echo "3. Review documentation: docs/how-to/security/secrets-management.md"
  exit 0
else
  echo -e "${RED}✗ Some tests failed. Please review the output above.${NC}"
  exit 1
fi
