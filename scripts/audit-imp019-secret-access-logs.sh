#!/usr/bin/env bash
# Read-only Secret Manager Data Access audit for IMP-019.
# Run from an approved VPC Service Controls perimeter, such as authorized Cloud Shell.
# Never prints secret values or raw log payloads.

set -euo pipefail

PROJECT_ID="${PROJECT_ID:-coreassistant-474022}"
START_TIME="${START_TIME:-2026-09-01T00:00:00Z}"
END_TIME="${END_TIME:-}"
OUTPUT_FILE="${OUTPUT_FILE:-}"

SECRETS=(
  PF_INCOME_API_KEY
  PF_REFERENCE_API_KEY
  PF_SVC_INCOME_API_KEY
  PF_SVC_REFERENCE_API_KEY
  PF_RATES_GDRIVE_EXPORT_FOLDER_ID
  PF_REFERENCE_DATABASE_URL
  PF_REFERENCE_GDRIVE_EXPORT_FOLDER_ID
)

fail() {
  printf 'ERROR: %s\n' "$1" >&2
  exit 1
}

command -v gcloud >/dev/null 2>&1 || fail 'gcloud is required'
command -v python3 >/dev/null 2>&1 || fail 'python3 is required'
gcloud projects describe "$PROJECT_ID" --format='value(projectId)' >/dev/null \
  || fail 'cannot access project; run from an approved perimeter'

secret_filter=""
for secret in "${SECRETS[@]}"; do
  [ -z "$secret_filter" ] || secret_filter+=' OR '
  secret_filter+="protoPayload.resourceName=\"projects/$(gcloud projects describe "$PROJECT_ID" --format='value(projectNumber)')/secrets/${secret}\""
done

QUERY='protoPayload.serviceName="secretmanager.googleapis.com" AND protoPayload.methodName:"AccessSecretVersion"'
QUERY+=" AND (${secret_filter})"

if [ -n "$END_TIME" ]; then
  QUERY+=" AND timestamp <= \"${END_TIME}\""
fi

LOG_JSON="$(gcloud logging read "$QUERY" --project "$PROJECT_ID" \
  --freshness=365d --format=json 2> >(tee /tmp/imp019-secret-log-error >&2))" \
  || fail 'Cloud Logging query failed; verify VPC perimeter and logging IAM'

REPORT="$(printf '%s' "$LOG_JSON" | python3 -c '
import json
import sys
from collections import Counter

secrets = set(sys.argv[1:])
rows = json.load(sys.stdin)
counts = Counter()
first_seen = {}
last_seen = {}
principals = {}
for row in rows:
    resource = row.get("protoPayload", {}).get("resourceName", "")
    secret = resource.split("/secrets/")[-1].split("/versions/")[0]
    if secret not in secrets:
        continue
    timestamp = row.get("timestamp", "unknown")
    principal = row.get("protoPayload", {}).get("authenticationInfo", {}).get("principalEmail", "unknown")
    counts[secret] += 1
    first_seen[secret] = min(first_seen.get(secret, timestamp), timestamp)
    last_seen[secret] = max(last_seen.get(secret, timestamp), timestamp)
    principals.setdefault(secret, set()).add(principal)

print("# IMP-019 Secret Manager access-log audit")
print()
print(f"- Matching records: `{sum(counts.values())}`")
print()
print("| Secret | Access count | First access | Last access | Principals |")
print("|---|---:|---|---|---|")
for secret in sorted(secrets):
    names = sorted(principals.get(secret, set()))
    principal_text = ", ".join(names) if names else "none observed"
    print(f"| `{secret}` | {counts.get(secret, 0)} | {first_seen.get(secret) or chr(45)} | {last_seen.get(secret) or chr(45)} | {principal_text} |")
' "${SECRETS[@]}")"

if [ -n "$OUTPUT_FILE" ]; then
  mkdir -p "$(dirname "$OUTPUT_FILE")"
  printf '%s\n' "$REPORT" > "$OUTPUT_FILE"
  printf 'Report written to %s\n' "$OUTPUT_FILE"
else
  printf '%s\n' "$REPORT"
fi
