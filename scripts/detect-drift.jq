# scripts/detect-drift.jq — what Git wants against what the cluster has, for scripts/detect-drift.sh (#3156).
#
#   jq -n -r --argjson desired '[...]' --argjson live '[...]' -f scripts/detect-drift.jq
#
# desired: the objects `kubectl kustomize` renders, as JSON. live: their live copies from `kubectl get`.
# Prints one line per finding and nothing when Git and the cluster agree:
#   MISSING <Kind>/<namespace>/<name>
#   DIFFERS <Kind>/<namespace>/<name> <.path>: want <json> have <json>
#
# Drift is a field Git sets that the cluster does not have, or has with another value. Fields only the server sets
# (status, uid, resourceVersion, managedFields, defaults) are not in the rendered object, so they are never reported.

def id: "\(.kind)/\(.metadata.namespace // "-")/\(.metadata.name)";

def path_text: reduce .[] as $p (""; . + (if ($p | type) == "number" then "[\($p)]" else ".\($p)" end));

# Every place `want` is not matched by `have`, as {path, want, have} (a list's length mismatch has `count: true`).
def mismatches($want; $have; $path):
  if ($want | type) == "object" then
    if ($have | type) != "object" then [{path: $path, want: $want, have: $have}]
    else [$want | to_entries[] | mismatches(.value; $have[.key]; $path + [.key])] | add // []
    end
  elif ($want | type) == "array" then
    if ($have | type) != "array" then [{path: $path, want: $want, have: $have}]
    elif ($want | length) != ($have | length) then [{path: $path, count: true, want: ($want | length), have: ($have | length)}]
    else [range(0; $want | length) as $i | mismatches($want[$i]; $have[$i]; $path + [$i])] | add // []
    end
  elif $want == $have then []
  else [{path: $path, want: $want, have: $have}]
  end;

($live | map({key: id, value: .}) | from_entries) as $by_id
| $desired[]
| id as $name
| if $by_id[$name] == null then "MISSING \($name)"
  else mismatches(.; $by_id[$name]; [])[]
    | "DIFFERS \($name) \(.path | path_text): want \(if .count then "\(.want) items" else (.want | tojson) end) have \(if .count then "\(.have)" else (.have | tojson) end)"
  end
