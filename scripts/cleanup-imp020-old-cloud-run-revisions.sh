#!/usr/bin/env bash
# Check and optionally delete old, no-traffic Cloud Run revisions for IMP-020.
# Keeps the latest six revisions per service. Read-only by default.

set -euo pipefail

PROJECT_ID="${PROJECT_ID:-coreassistant-474022}"
REGION="${REGION:-us-central1}"
KEEP_COUNT="${KEEP_COUNT:-6}"
CONFIRMATION="${CONFIRM_CLOUD_RUN_REVISION_DELETE:-}"
DELETE_MODE=false
SERVICES=(pf-svc-reference pf-svc-income pf-svc-gateway-proxy)
GATEWAY_BASE_URL="${GATEWAY_BASE_URL:-https://pf-svc-88uq0qjn.uc.gateway.dev}"

fail() {
  printf 'ERROR: %s\n' "$1" >&2
  exit 1
}

usage() {
  cat <<'EOF'
Usage:
  cleanup-imp020-old-cloud-run-revisions.sh --check
  cleanup-imp020-old-cloud-run-revisions.sh --delete

Defaults:
  KEEP_COUNT=6
  CONFIRM_CLOUD_RUN_REVISION_DELETE=IMP-020-REVISION-APPROVED  # required to delete

The script never deletes a revision receiving traffic and does not remove image digests.
Run only after the service rollback window is explicitly closed.
EOF
}

while (($# > 0)); do
  case "$1" in
    --check) ;;
    --delete) DELETE_MODE=true ;;
    --help|-h) usage; exit 0 ;;
    *) usage >&2; fail "unknown argument: $1" ;;
  esac
  shift
done

for command_name in gcloud curl python3; do
  command -v "$command_name" >/dev/null 2>&1 || fail "missing command: $command_name"
done

[ "$KEEP_COUNT" -ge 2 ] || fail 'KEEP_COUNT must be at least 2'
gcloud projects describe "$PROJECT_ID" --format='value(projectId)' >/dev/null \
  || fail 'cannot access project from this environment'

candidates_file="$(mktemp)"
trap 'rm -f "$candidates_file"' EXIT

for service in "${SERVICES[@]}"; do
  traffic="$(gcloud run services describe "$service" --project "$PROJECT_ID" \
    --region "$REGION" --format='value(status.traffic[].revisionName)')" \
    || fail "cannot inspect service: $service"
  revisions="$(gcloud run revisions list --service "$service" --project "$PROJECT_ID" \
    --region "$REGION" --format=json)" \
    || fail "cannot list revisions: $service"
  printf '%s' "$revisions" | python3 -c '
import json
import sys

service = sys.argv[1]
keep_count = int(sys.argv[2])
traffic = set(sys.argv[3].split())
rows = json.load(sys.stdin)
rows.sort(key=lambda row: row.get("metadata", {}).get("creationTimestamp", ""), reverse=True)
keep = {row.get("metadata", {}).get("name") for row in rows[:keep_count]}
for row in rows[keep_count:]:
    name = row.get("metadata", {}).get("name")
    if name and name not in traffic:
        print(service + "\t" + name)
' "$service" "$KEEP_COUNT" "$traffic" >> "$candidates_file"
  printf '%s current traffic: %s\n' "$service" "$traffic"
done

printf '%s\n' 'Revision deletion candidates:'
if [ ! -s "$candidates_file" ]; then
  printf '%s\n' 'none'
  exit 0
fi
cat "$candidates_file"

if [ "$DELETE_MODE" = false ]; then
  printf '%s\n' 'Read-only check complete. Nothing deleted.'
  exit 0
fi

[ "$CONFIRMATION" = IMP-020-REVISION-APPROVED ] \
  || fail 'set CONFIRM_CLOUD_RUN_REVISION_DELETE=IMP-020-REVISION-APPROVED'

while IFS=$'\t' read -r service revision; do
  [ -n "$service" ] && [ -n "$revision" ] || continue
  printf 'Deleting %s/%s\n' "$service" "$revision"
  gcloud run revisions delete "$revision" --project "$PROJECT_ID" \
    --region "$REGION" --quiet \
    || fail "revision deletion failed: $service/$revision"
done < "$candidates_file"

for path in /reference/health /income/health; do
  status="$(curl --silent --show-error --output /dev/null --write-out '%{http_code}' \
    --max-time 30 "${GATEWAY_BASE_URL}${path}")" \
    || fail "post-delete gateway request failed: $path"
  [ "$status" = 200 ] || fail "post-delete gateway health returned $status: $path"
  printf 'Post-delete gateway %s: %s\n' "$path" "$status"
done

printf 'Cloud Run revision cleanup completed.\n'
