#!/usr/bin/env bats
# scripts/board-migrate.sh: copy the cards of the old board into the org board and set their fields.
# gh is stubbed with a small stateful fake of the org board; the real one is never called.

bats_require_minimum_version 1.5.0

setup() {
  SCRIPT="${BATS_TEST_DIRNAME}/../../../scripts/board-migrate.sh"
  export LOG="${BATS_TEST_TMPDIR}/gh.log"
  export STATE="${BATS_TEST_TMPDIR}/new-items.json"
  export FIX="${BATS_TEST_TMPDIR}"
  export WORKFLOW_SETTLE=0
  U=https://github.com/uFawkes/fawkes/issues
  cat > "$FIX/old.json" << JSON
{"items":[
 {"id":"o1","content":{"url":"$U/1"},"status":"Done","release":"Suite hygiene","priority":"P1","gate":"PR review"},
 {"id":"o2","content":{"url":"$U/2"},"status":"In Progress","release":null,"priority":null,"gate":null},
 {"id":"o3","content":{"url":"$U/3"},"status":"Backlog","release":"Gone Release","priority":"P2","gate":null},
 {"id":"o4","content":{"url":"$U/4"},"status":"Done","release":"AI 2.0","priority":null,"gate":null},
 {"id":"o5","content":{"type":"DraftIssue"},"status":"Backlog","release":null,"priority":null,"gate":null}
]}
JSON
  echo "[{\"id\":\"n4\",\"content\":{\"url\":\"$U/4\"},\"status\":\"Backlog\",\"release\":\"AI 2.0\"}]" > "$STATE"
  cat > "$FIX/fields.json" << 'JSON'
{"fields":[
 {"id":"F-Status","name":"Status","options":[{"id":"O-Backlog","name":"Backlog"},{"id":"O-InProgress","name":"In Progress"},{"id":"O-Done","name":"Done"}]},
 {"id":"F-Release","name":"Release","options":[{"id":"O-Hygiene","name":"Suite hygiene"},{"id":"O-AI2","name":"AI 2.0"}]},
 {"id":"F-Priority","name":"Priority","options":[{"id":"O-P1","name":"P1"},{"id":"O-P2","name":"P2"}]},
 {"id":"F-Gate","name":"Gate","options":[{"id":"O-PRR","name":"PR review"}]},
 {"id":"F-Title","name":"Title"}
]}
JSON
  mkdir -p "${BATS_TEST_TMPDIR}/bin"
  cat > "${BATS_TEST_TMPDIR}/bin/gh" << 'STUB'
#!/usr/bin/env bash
echo "$*" >> "$LOG"
case "$*" in
  # The REST rate_limit endpoint lags the real GraphQL budget (it said 1754 when 70 were left), so it always says plenty.
  "api rate_limit "*) echo 5000 ;;
  "api graphql "*rateLimit*) echo "${GH_QUOTA:-5000} 2026-12-23T10:24:24Z" ;;
  "project item-list 7 "*) cat "$FIX/old.json" ;;
  "project item-list 1 "*) jq '{items: .}' "$STATE" ;;
  "project view 1 "*) echo '{"id":"PVT_new"}' ;;
  "project field-list 1 "*) cat "$FIX/fields.json" ;;
  "project item-add 1 "*)
    all="$*"; url="${all#*--url }"; url="${url%% *}"
    n=$(jq length "$STATE")
    jq --arg u "$url" --arg id "new$n" '. + [{id:$id, content:{url:$u}, status:"Backlog"}]' "$STATE" > "$STATE.tmp" && mv "$STATE.tmp" "$STATE"
    ;;
  "project item-edit "*)
    set -- $*
    while [[ $# -gt 0 ]]; do case "$1" in --id) id=$2;; --field-id) fid=$2;; --single-select-option-id) oid=$2;; esac; shift; done
    fname=$(jq -r --arg f "$fid" '.fields[]|select(.id==$f)|.name|ascii_downcase' "$FIX/fields.json")
    oname=$(jq -r --arg o "$oid" '.fields[].options[]?|select(.id==$o)|.name' "$FIX/fields.json")
    jq --arg id "$id" --arg k "$fname" --arg v "$oname" 'map(if .id==$id then .[$k]=$v else . end)' "$STATE" > "$STATE.tmp" && mv "$STATE.tmp" "$STATE"
    ;;
esac
exit 0
STUB
  chmod +x "${BATS_TEST_TMPDIR}/bin/gh"
  export PATH="${BATS_TEST_TMPDIR}/bin:${PATH}"
}

mutations() { grep -E "^project item-(add|edit)" "$LOG" || true; }

@test "dry-run changes nothing and names what it would do" {
  run "$SCRIPT" dry-run
  [ "$status" -eq 0 ]
  [ -z "$(mutations)" ]
  [[ "$output" == *"would add $U/1"* ]]
  [[ "$output" == *"would add $U/2"* ]]
  [[ "$output" != *"would add $U/4"* ]]
}

@test "apply adds each missing card once and not the one already there" {
  run "$SCRIPT" apply
  [ "$status" -eq 0 ]
  [ "$(grep -c '^project item-add' "$LOG")" -eq 3 ]
  run ! grep -q "item-add 1 --owner uFawkes --url $U/4" "$LOG"
}

@test "Status is set last, after every other field, so the board workflows cannot undo it" {
  run "$SCRIPT" apply
  [ "$status" -eq 0 ]
  last_other=$(grep -n -E "^project item-edit .*--field-id F-(Release|Priority|Gate) " "$LOG" | tail -n 1 | cut -d: -f1)
  first_status=$(grep -n -E "^project item-edit .*--field-id F-Status " "$LOG" | head -n 1 | cut -d: -f1)
  [ -n "$last_other" ] && [ -n "$first_status" ]
  [ "$last_other" -lt "$first_status" ]
}

@test "the board ends with the old board's values, and the card already there is fixed" {
  run "$SCRIPT" apply
  [ "$status" -eq 0 ]
  [ "$(jq -r --arg u "$U/1" '.[]|select(.content.url==$u)|"\(.status)/\(.release)/\(.priority)/\(.gate)"' "$STATE")" = "Done/Suite hygiene/P1/PR review" ]
  [ "$(jq -r --arg u "$U/4" '.[]|select(.content.url==$u)|.status' "$STATE")" = "Done" ]
}

@test "a value with no option on the new board is logged and the card is still migrated" {
  run "$SCRIPT" apply
  [ "$status" -eq 0 ]
  [[ "$output" == *"no option Release=Gone Release"* ]]
  [ "$(jq -r --arg u "$U/3" '.[]|select(.content.url==$u)|.priority' "$STATE")" = "P2" ]
}

@test "a card with no URL is logged, not migrated, and does not stop the run" {
  run "$SCRIPT" apply
  [ "$status" -eq 0 ]
  [[ "$output" == *"no URL"* ]]
  [ "$(jq length "$STATE")" -eq 4 ]
}

@test "a second apply changes nothing" {
  "$SCRIPT" apply
  : > "$LOG"
  run "$SCRIPT" apply
  [ "$status" -eq 0 ]
  [ -z "$(mutations)" ]
}

@test "apply stops before any change when the GraphQL quota is under the floor" {
  GH_QUOTA=10 QUOTA_FLOOR=300 run "$SCRIPT" apply
  [ "$status" -eq 75 ]
  [[ "$output" == *"quota"* ]]
  [ -z "$(mutations)" ]
}

@test "the quota guard asks GraphQL, not the REST endpoint that lags it" {
  GH_QUOTA=10 run "$SCRIPT" apply
  [ "$status" -eq 75 ]
  [[ "$output" == *"10"* && "$output" == *"2026-12-23T10:24:24Z"* ]]
  run ! grep -q "^api rate_limit" "$LOG"
}

@test "verify and dry-run also stop when the quota is under the floor" {
  GH_QUOTA=10 run "$SCRIPT" verify
  [ "$status" -eq 75 ]
  GH_QUOTA=10 run "$SCRIPT" dry-run
  [ "$status" -eq 75 ]
  run ! grep -q "^project item-list" "$LOG"
}

@test "verify fails when the boards differ and passes after apply" {
  # Without the card whose Release has no option on the new board, which verify rightly keeps flagging.
  jq '(.items[] | select(.id == "o3") | .release) = null' "$FIX/old.json" > "$FIX/old.tmp" && mv "$FIX/old.tmp" "$FIX/old.json"
  run "$SCRIPT" verify
  [ "$status" -eq 1 ]
  "$SCRIPT" apply
  run "$SCRIPT" verify
  [ "$status" -eq 0 ]
}

@test "verify says how many cards agree" {
  jq '(.items[] | select(.id == "o3") | .release) = null' "$FIX/old.json" > "$FIX/old.tmp" && mv "$FIX/old.tmp" "$FIX/old.json"
  "$SCRIPT" apply
  run "$SCRIPT" verify
  [ "$status" -eq 0 ]
  [[ "$output" == *"the boards agree: 4 cards"* ]]
}

@test "an unknown action is refused" {
  run "$SCRIPT" frobnicate
  [ "$status" -ne 0 ]
}
