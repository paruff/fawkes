#!/usr/bin/env bash
# =============================================================================
# File: scripts/smoke-service-image.sh
# Purpose: Start a built service image and prove it works: health endpoint,
#          Docker HEALTHCHECK, and for database services a write and a read
#          against a real Postgres.
# Usage: scripts/smoke-service-image.sh <service> <image>
#        <service> is the directory under services/, e.g. vsm or samples/sample-python-app
# =============================================================================
set -euo pipefail

service="${1:?usage: $0 <service> <image>}"
image="${2:?usage: $0 <service> <image>}"
run="smoke-$$"
network="$run-net"
app="$run-app"
password="smoke"
token="smoke-token"

cleanup() {
  docker rm -f "$app" "$run-db" "$run-redis" > /dev/null 2>&1 || true
  docker network rm "$network" > /dev/null 2>&1 || true
}
trap cleanup EXIT

fail() {
  echo "SMOKE FAILED ($service): $1" >&2
  echo "--- container log (last 40 lines)" >&2
  docker logs "$app" 2>&1 | tail -40 >&2 || true
  exit 1
}

# --- what each service needs --------------------------------------------------
port=8000
health="/health"
database="" # sqlalchemy | asyncpg | vsm
prepare=""  # command run in the image before it starts (schema)
redis=0
kubeconfig=0 # reads a cluster config at startup
expect_db=0  # the health body must say the database is connected
requests=()  # "METHOD|path|json|expected status"
extra_env=()
case "$service" in
  mcp-k8s-server)
    port=8080
    health="/healthz"
    kubeconfig=1
    ;;
  samples/sample-java-app)
    port=8080
    # what its k8s manifest probes; Spring enables these by itself only in a cluster
    health="/actuator/health/readiness"
    extra_env=(-e MANAGEMENT_ENDPOINT_HEALTH_PROBES_ENABLED=true)
    requests=('GET|/actuator/health/liveness||200' 'GET|/api/health||200')
    ;;
  samples/sample-nodejs-app) port=3000 ;;
  smart-alerting) redis=1 ;;
  insights)
    database=sqlalchemy
    prepare="alembic upgrade head"
    expect_db=1
    requests=('POST|/categories|{"name":"smoke","slug":"smoke"}|201' 'GET|/categories||200' 'GET|/insights||200')
    ;;
  discovery-metrics)
    database=sqlalchemy
    # no migrations in this service yet
    prepare="python -c 'from app.models import Base; from app.database import engine; Base.metadata.create_all(engine)'"
    expect_db=1
    requests=('POST|/api/v1/insights|{"title":"t","description":"d","source":"s","category":"c","priority":"high","status":"draft"}|201' 'GET|/api/v1/insights||200')
    ;;
  experimentation)
    database=sqlalchemy
    requests=('POST|/api/v1/experiments|{"name":"smoke","description":"d","hypothesis":"h","variants":[{"name":"a","allocation":0.5},{"name":"b","allocation":0.5}],"metrics":["m"]}|200,201' 'GET|/api/v1/experiments||200')
    ;;
  feedback)
    database=sqlalchemy # plain postgresql:// URL, read by asyncpg
    expect_db=1
    requests=('POST|/api/v1/feedback|{"rating":5,"category":"ci","comment":"smoke"}|201' 'GET|/api/v1/feedback||200')
    ;;
  nps)
    database=sqlalchemy # plain postgresql:// URL, read by asyncpg
    expect_db=1
    requests=('POST|/api/v1/survey/generate?user_id=u&email=a%40b.co||200' 'GET|/api/v1/nps/metrics||200')
    ;;
  devex-survey-automation)
    database=asyncpg
    expect_db=1
    requests=('POST|/api/v1/survey/distribute|{"type":"pulse","test_mode":true,"test_users":["a@b.co"]}|200' 'GET|/api/v1/survey/campaigns||200')
    ;;
  space-metrics)
    database=asyncpg
    extra_env=(-e "SPACE_METRICS_TOKEN=$token") # the write routes require it
    requests=('POST|/api/v1/surveys/pulse/submit|{"flow_state_days":3,"valuable_work_percentage":60,"cognitive_load":3}|200' 'GET|/api/v1/metrics/space||200' 'GET|/metrics||200')
    ;;
  vsm)
    database=vsm
    prepare="alembic upgrade head"
    health="/api/v1/health"
    expect_db=1
    requests=('POST|/api/v1/work-items|{"title":"smoke","type":"feature"}|201' 'GET|/api/v1/stages||200')
    ;;
  *) ;; # no database: health endpoint and HEALTHCHECK only
esac

# --- dependencies ---------------------------------------------------------------
docker network create "$network" > /dev/null
env_args=(-e "ADMIN_TOKEN=$token" ${extra_env[@]+"${extra_env[@]}"})
if [[ -n "$database" ]]; then
  docker run -d --name "$run-db" --network "$network" -e "POSTGRES_PASSWORD=$password" -e POSTGRES_DB=smoke postgres:18-alpine > /dev/null
  for _ in $(seq 1 60); do
    docker exec "$run-db" pg_isready -h 127.0.0.1 -U postgres -q 2> /dev/null && break
    sleep 1
  done
  docker exec "$run-db" pg_isready -h 127.0.0.1 -U postgres -q || fail "Postgres did not start"
  url="postgresql://postgres:$password@$run-db:5432/smoke"
  [[ "$database" == "asyncpg" ]] && url="postgresql+asyncpg://postgres:$password@$run-db:5432/smoke"
  env_args+=(-e "DATABASE_URL=$url")
  if [[ "$database" == "vsm" ]]; then
    env_args+=(-e "DATABASE_HOST=$run-db" -e DATABASE_NAME=smoke -e DATABASE_USER=postgres -e "DATABASE_PASSWORD=$password")
  fi
fi
if [[ $redis -eq 1 ]]; then
  docker run -d --name "$run-redis" --network "$network" redis:7-alpine > /dev/null
  env_args+=(-e "REDIS_HOST=$run-redis")
fi

if [[ -n "$prepare" ]]; then
  docker run --rm --network "$network" "${env_args[@]}" --entrypoint sh "$image" -c "$prepare" \
    || fail "schema step failed: $prepare"
fi

# --- start ----------------------------------------------------------------------
health_args=()
if [[ "$(docker image inspect -f '{{if .Config.Healthcheck}}yes{{end}}' "$image")" == "yes" ]]; then
  health_args=(--health-interval=3s --health-start-period=0s --health-retries=30)
fi
[[ $kubeconfig -eq 1 ]] && env_args+=(-e KUBECONFIG=/tmp/kubeconfig)
docker create --name "$app" --network "$network" -p "127.0.0.1::$port" "${env_args[@]}" ${health_args[@]+"${health_args[@]}"} "$image" > /dev/null
if [[ $kubeconfig -eq 1 ]]; then
  # A placeholder that points nowhere: enough to start, no cluster is contacted.
  placeholder=$(mktemp)
  printf '%s\n' 'apiVersion: v1' 'kind: Config' 'current-context: smoke' \
    'clusters: [{name: smoke, cluster: {server: "http://127.0.0.1:1"}}]' \
    'users: [{name: smoke, user: {}}]' \
    'contexts: [{name: smoke, context: {cluster: smoke, user: smoke}}]' > "$placeholder"
  chmod 644 "$placeholder"
  docker cp "$placeholder" "$app:/tmp/kubeconfig"
  rm -f "$placeholder"
fi
docker start "$app" > /dev/null
base="http://$(docker port "$app" "$port/tcp" | head -1)"

body=""
for _ in $(seq 1 90); do
  [[ "$(docker inspect -f '{{.State.Running}}' "$app")" == "true" ]] || fail "container exited"
  if body=$(curl -fsS --max-time 5 "$base$health" 2> /dev/null); then break; fi
  body=""
  sleep 1
done
[[ -n "$body" ]] || fail "$health did not answer within 90 seconds"
echo "ok   GET $health"

if [[ $expect_db -eq 1 ]]; then
  grep -qE '"database_connected" *: *true' <<< "$body" || fail "$health does not report the database: $body"
  echo "ok   health reports the database connected"
fi

if [[ ${#health_args[@]} -gt 0 ]]; then
  status=""
  for _ in $(seq 1 40); do
    status=$(docker inspect -f '{{.State.Health.Status}}' "$app")
    [[ "$status" == "healthy" ]] && break
    sleep 2
  done
  [[ "$status" == "healthy" ]] || fail "Docker HEALTHCHECK is '$status': $(docker inspect -f '{{range .State.Health.Log}}{{.Output}}{{end}}' "$app" | tail -5)"
  echo "ok   Docker HEALTHCHECK healthy"
fi

# --- database behaviour -----------------------------------------------------------
for request in ${requests[@]+"${requests[@]}"}; do
  IFS='|' read -r method path json expected <<< "$request"
  data=()
  [[ -n "$json" ]] && data=(-H "Content-Type: application/json" --data "$json")
  out=$(curl -sS --max-time 30 -o /tmp/"$run".body -w '%{http_code}' -X "$method" -H "Authorization: Bearer $token" ${data[@]+"${data[@]}"} "$base$path")
  [[ ",$expected," == *",$out,"* ]] || fail "$method $path returned $out, expected $expected: $(head -c 400 /tmp/"$run".body)"
  rm -f /tmp/"$run".body
  echo "ok   $method $path -> $out"
done

echo "SMOKE PASSED ($service)"
