#!/usr/bin/env bash
# Store the platform's generated secrets in OpenBao (ADR-037). External Secrets turns
# each into the Kubernetes Secret of the same name (platform/apps/openbao-secrets/).
# Safe to re-run: a value already in OpenBao is never replaced. A Kubernetes Secret
# that predates OpenBao is copied in unchanged, so no password changes.
# Runs after Argo CD has started OpenBao; uses the current kubectl context.
set -euo pipefail

source "$(dirname "${BASH_SOURCE[0]}")/lib/openbao.sh"
wait_for_openbao

# rand <bytes>: hex; exits non-zero rather than print a short value.
rand() {
  local value
  value="$(openssl rand -hex "$1")"
  [[ ${#value} -eq $(($1 * 2)) ]] || exit 1
  echo "$value"
}

# store <namespace> <name> <command that prints the JSON to store when there is none>
store() {
  local namespace="$1" name="$2" path="$1/$2" json how rc=0 existing
  shift 2
  check_path "$path"
  # kubectl reports the expected "not found" (2) on stderr; real failures are reported below.
  writer_token | in_bao "bao kv get -mount=secret $path > /dev/null 2>&1" 2> /dev/null || rc=$?
  case "$rc" in
    0)
      echo "keep    $path"
      return
      ;;
    2) ;; # not found
    *)
      echo "cannot read $path from OpenBao (exit $rc); nothing changed" >&2
      exit 1
      ;;
  esac
  # Generate only when the Secret is really absent: on any other error a new
  # password would replace a working one.
  if existing="$(kubectl -n "$namespace" get secret "$name" -o json 2>&1)"; then
    json="$(jq -c '.data | map_values(@base64d)' <<< "$existing")"
    how=copied
  elif [[ "$existing" == *"(NotFound)"* ]]; then
    json="$("$@")"
    how=created
  else
    echo "cannot read Secret $path: $existing" >&2
    exit 1
  fi
  if [[ "$how" == created ]]; then
    # Create-only: if another run stored the path between our read and this write,
    # keep theirs rather than replacing a value pods may already hold.
    if ! bao_put "$path" "$json" 0; then
      writer_token | in_bao "bao kv get -mount=secret $path > /dev/null 2>&1" 2> /dev/null \
        || {
          echo "cannot store $path in OpenBao" >&2
          exit 1
        }
      echo "keep    $path (stored concurrently)"
      return
    fi
  else
    bao_put "$path" "$json"
  fi
  printf '%-7s %s\n' "$how" "$path"
}

grafana_admin() { jq -n --arg p "$(rand 24)" '{"admin-user": "admin", "admin-password": $p}'; }

webhook_key() { jq -n --arg t "$(rand 20)" '{secretToken: $t}'; }

# smart-alerting: a generated API token. The channel credentials (mattermost-webhook-url,
# slack-webhook-url, pagerduty-api-key) are optional in the Deployment: add them with put-secret.sh.
smart_alerting_secrets() { jq -n --arg t "$(rand 32)" '{"alerting-api-token": $t}'; }

# space-metrics: the token its write routes require; the survey service sends it.
space_metrics_secrets() { jq -n --arg t "$(rand 32)" '{"api-token": $t}'; }

# Unleash's token format is <project>:<environment>.<secret> (#2717).
unleash_secrets() {
  jq -n --arg p "$(rand 24)" --arg a "$(rand 32)" --arg c "$(rand 32)" \
    '{ADMIN_PASSWORD: $p, INIT_ADMIN_API_TOKENS: "*:*.\($a)", INIT_CLIENT_API_TOKENS: "*:development.\($c)"}'
}

# SonarQube: the passcode for its internal monitoring endpoint (chart monitoringPasscodeSecretName).
# Dev-only Dex test login (exception to ADR-043, tests/acceptance/member_journeys): a password and its
# bcrypt hash per test user. Dex reads the hashes; the member journey tests read the passwords.
dex_test_users() {
  command -v htpasswd > /dev/null || {
    echo "htpasswd not found (macOS has it; Debian/Ubuntu: apache2-utils)" >&2
    exit 1
  }
  local role password hash args=()
  for role in developer approver outsider; do
    password="$(rand 24)"
    # htpasswd prints ":$2y$..."; Dex's bcrypt reads the same hash as $2a$.
    hash="$(htpasswd -nbBC 10 "" "$password" | tr -d ':\n' | sed 's/^\$2y\$/$2a$/')"
    [[ "$hash" == '$2a$10$'* ]] || exit 1
    args+=(--arg "${role}_password" "$password" --arg "${role}_hash" "$hash")
  done
  jq -n "${args[@]}" '{
    "developer-password": $developer_password, "developer-hash": $developer_hash,
    "approver-password": $approver_password, "approver-hash": $approver_hash,
    "outsider-password": $outsider_password, "outsider-hash": $outsider_hash
  }'
}
# The client secret Dex and Grafana share for Grafana's sign-in through Dex (#3418).
grafana_dex_client() { jq -n --arg s "$(rand 32)" '{clientSecret: $s}'; }
# The client secret Dex and Backstage share for Backstage's sign-in through Dex, and the secret that
# signs Backstage's own login session (#3463).
backstage_dex_client() { jq -n --arg s "$(rand 32)" '{clientSecret: $s}'; }
backstage_session() { jq -n --arg s "$(rand 32)" '{AUTH_SESSION_SECRET: $s}'; }
sonarqube_monitoring() { jq -n --arg p "$(rand 24)" '{passcode: $p}'; }

# db_login <user> <database> [uri scheme]: a login for the shared CloudNativePG cluster.
db_login() {
  jq -n --arg u "$1" --arg d "$2" --arg s "${3:-postgresql}" --arg p "$(rand 24)" \
    --arg h db-shared-dev-rw.fawkes.svc.cluster.local '{
      username: $u, password: $p, database: $d, dbname: $d, host: $h, port: "5432",
      uri: "\($s)://\($u):\($p)@\($h):5432/\($d)",
      pgpass: "\($h):5432:\($d):\($u):\($p)"
    }'
}

store monitoring grafana-admin grafana_admin
# HMAC key for the GitHub webhook; paste the same value into the webhook's "Secret" field.
store fawkes github-webhook-secret webhook_key
store fawkes smart-alerting-secrets smart_alerting_secrets
store fawkes space-metrics-secrets space_metrics_secrets
store fawkes unleash-secret unleash_secrets
store fawkes sonarqube-monitoring sonarqube_monitoring
store argocd argocd-dex-test-users dex_test_users
store argocd argocd-grafana-dex grafana_dex_client
store argocd argocd-backstage-dex backstage_dex_client
store fawkes backstage-session backstage_session
store fawkes db-shared-dev-credentials db_login app app
store fawkes db-backstage-credentials db_login backstage_user backstage_db
store fawkes db-datahub-credentials db_login datahub_user datahub
store fawkes db-discovery-credentials db_login discovery_user discovery_metrics
store fawkes db-experiment-credentials db_login experiment_user experiment
store fawkes db-focalboard-credentials db_login focalboard_user focalboard
store fawkes db-harbor-credentials db_login harbor_user harbor
store fawkes db-plausible-credentials db_login plausible_user plausible_db
store fawkes db-sonarqube-credentials db_login sonarqube_user sonarqube
store fawkes db-space-metrics-credentials db_login space_metrics_user space_metrics postgresql+asyncpg
store fawkes db-unleash-credentials db_login unleash_user unleash
store fawkes db-vsm-credentials db_login vsm_user vsm_db
store fawkes penpot-db-credentials db_login penpot penpot
