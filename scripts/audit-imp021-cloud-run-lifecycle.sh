#!/usr/bin/env bash
# Weekly read-only Cloud Run and Artifact Registry lifecycle audit.
# This script never changes traffic, IAM, secrets, images, packages, or revisions.

set -euo pipefail

PROJECT_ID="${PROJECT_ID:-coreassistant-474022}"
REGION="${REGION:-us-central1}"
KEEP_COUNT="${KEEP_COUNT:-6}"
GATEWAY_BASE_URL="${GATEWAY_BASE_URL:-https://pf-svc-88uq0qjn.uc.gateway.dev}"
OUTPUT_FILE="${OUTPUT_FILE:-}"

SERVICES=(pf-svc-reference pf-svc-income pf-svc-gateway-proxy)
REPOSITORIES=(pf-svc-reference pf-svc-income cloud-run-source-deploy)

fail() {
  printf 'ERROR: %s\n' "$1" >&2
  exit 1
}

require_command() {
  command -v "$1" >/dev/null 2>&1 || fail "missing command: $1"
}

for command_name in gcloud curl python3; do
  require_command "$command_name"
done

[ "$KEEP_COUNT" -ge 2 ] || fail 'KEEP_COUNT must be at least 2'
gcloud projects describe "$PROJECT_ID" --format='value(projectId)' >/dev/null \
  || fail 'cannot access project; run from an approved perimeter'

REPORT="$(mktemp)"
TOKEN_FILE="$(mktemp)"
trap 'rm -f "$REPORT" "$TOKEN_FILE"' EXIT

# Cloud Run Jobs provide identity through the metadata server, while local runs may
# already have an active gcloud account. Use a short-lived metadata token when present.
if curl --silent --show-error --fail --connect-timeout 3 --max-time 10 \
    -H 'Metadata-Flavor: Google' \
    'http://metadata.google.internal/computeMetadata/v1/instance/service-accounts/default/token' \
    | python3 -c 'import json,sys; print(json.load(sys.stdin)["access_token"])' > "$TOKEN_FILE" 2>/dev/null; then
  export CLOUDSDK_AUTH_ACCESS_TOKEN="$(cat "$TOKEN_FILE")"
fi

{
  printf '# IMP-021 Cloud Run lifecycle audit\n\n'
  printf -- '- Timestamp: `%s`\n' "$(date -u '+%Y-%m-%dT%H:%M:%SZ')"
  printf -- '- Project: `%s`\n' "$PROJECT_ID"
  printf -- '- Region: `%s`\n\n' "$REGION"

  printf '## Active services and images\n\n'
  printf '| Service | Traffic revision | Image |\n|---|---|---|\n'
  for service in "${SERVICES[@]}"; do
    traffic="$(gcloud run services describe "$service" --project "$PROJECT_ID" \
      --region "$REGION" --format='value(status.traffic[0].revisionName)')"
    image="$(gcloud run services describe "$service" --project "$PROJECT_ID" \
      --region "$REGION" --format='value(spec.template.spec.containers[0].image)')"
    printf '| `%s` | `%s` | `%s` |\n' "$service" "$traffic" "$image"
  done

  printf '\n## Revision candidates\n\n'
  printf 'The audit keeps the latest %s revisions per service and excludes revisions receiving traffic.\n\n' "$KEEP_COUNT"
  for service in "${SERVICES[@]}"; do
    traffic="$(gcloud run services describe "$service" --project "$PROJECT_ID" \
      --region "$REGION" --format='value(status.traffic[].revisionName)')"
    candidates="$(gcloud run revisions list --service "$service" --project "$PROJECT_ID" \
      --region "$REGION" --format=json | python3 -c '
import json
import sys

keep_count = int(sys.argv[1])
traffic = set(sys.argv[2].split())
rows = json.load(sys.stdin)
rows.sort(key=lambda row: row.get("metadata", {}).get("creationTimestamp", ""), reverse=True)
keep = {row.get("metadata", {}).get("name") for row in rows[:keep_count]}
for row in rows[keep_count:]:
    name = row.get("metadata", {}).get("name")
    created = row.get("metadata", {}).get("creationTimestamp", "")
    if name and name not in traffic:
        print(f"- `{name}` created `{created}`")
' "$KEEP_COUNT" "$traffic")"
    printf '### `%s`\n\n' "$service"
    if [ -n "$candidates" ]; then
      printf '%s\n' "$candidates"
    else
      printf '%s\n' 'No deletion candidates.'
    fi
    printf '\n'
  done

  printf '## Artifact Registry repositories\n\n'
  for repository in "${REPOSITORIES[@]}"; do
    policy="$(gcloud artifacts repositories describe "$repository" --project "$PROJECT_ID" \
      --location "$REGION" --format='value(cleanupPolicyDryRun)' 2>/dev/null || true)"
    printf -- '- `%s`: cleanupPolicyDryRun=%s\n' "$repository" "${policy:-enforced-or-unreported}"
  done

  printf '\n## Gateway health\n\n'
  for path in /reference/health /income/health; do
    status="$(curl --silent --show-error --output /dev/null --write-out '%{http_code}' \
      --max-time 30 "${GATEWAY_BASE_URL}${path}")"
    printf -- '- `%s`: `%s`\n' "$path" "$status"
  done

  printf '\n## Safety\n\n'
  printf '%s\n' '- Read-only audit; no deletion or IAM mutation performed.'
  printf '%s\n' '- Review and approve candidates separately before any cleanup execution.'
} > "$REPORT"

if [ -n "$OUTPUT_FILE" ]; then
  mkdir -p "$(dirname "$OUTPUT_FILE")"
  cp "$REPORT" "$OUTPUT_FILE"
  printf 'Report written to %s\n' "$OUTPUT_FILE"
else
  cat "$REPORT"
fi
