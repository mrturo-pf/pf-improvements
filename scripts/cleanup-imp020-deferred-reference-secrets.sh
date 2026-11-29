#!/usr/bin/env bash
# Reconcile and optionally retire the three deferred reference/Drive secrets.
# Run only after the owner confirms no external or rollback consumer remains.
# This script never reads or prints secret values.

set -euo pipefail

PROJECT_ID="${PROJECT_ID:-coreassistant-474022}"
REGION="${REGION:-us-central1}"
SERVICE="${SERVICE:-pf-svc-reference}"
EXPECTED_REVISION="${EXPECTED_REVISION:-pf-svc-reference-00018-w84}"
GATEWAY_BASE_URL="${GATEWAY_BASE_URL:-https://pf-svc-88uq0qjn.uc.gateway.dev}"
CONFIRMATION="${CONFIRM_DEFERRED_REFERENCE_SECRET_DELETE:-}"
DELETE_MODE=false

SECRETS=(
  PF_RATES_GDRIVE_EXPORT_FOLDER_ID
  PF_REFERENCE_DATABASE_URL
  PF_REFERENCE_GDRIVE_EXPORT_FOLDER_ID
)

fail() {
  printf 'ERROR: %s\n' "$1" >&2
  exit 1
}

usage() {
  cat <<'EOF'
Usage:
  cleanup-imp020-deferred-reference-secrets.sh --check
  cleanup-imp020-deferred-reference-secrets.sh --delete

Required for deletion:
  CONFIRM_DEFERRED_REFERENCE_SECRET_DELETE=IMP-020-REFERENCE-APPROVED

The command must run from an approved VPC Service Controls perimeter. It does not bypass
VPN, VPC Service Controls, IAM, or organization policy.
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

gcloud projects describe "$PROJECT_ID" --format='value(projectId)' >/dev/null \
  || fail "cannot access project; use an approved perimeter"

service_env="$(gcloud run services describe "$SERVICE" --project "$PROJECT_ID" \
  --region "$REGION" --format='yaml(status.traffic,spec.template.spec.containers[].env)')" \
  || fail "cannot inspect Cloud Run service"

printf '%s\n' "$service_env" | grep -q 'name: PF_SVC_REFERENCE_DATABASE_URL' \
  || fail "current database secret reference is missing"
printf '%s\n' "$service_env" | grep -q 'name: PF_SVC_REFERENCE_GDRIVE_EXPORT_FOLDER_ID' \
  || fail "current Drive folder secret reference is missing"
if printf '%s\n' "$service_env" | grep -Eq \
  'PF_RATES_GDRIVE_EXPORT_FOLDER_ID|PF_REFERENCE_DATABASE_URL|PF_REFERENCE_GDRIVE_EXPORT_FOLDER_ID'; then
  fail "active reference template still contains a deferred legacy secret"
fi

traffic_revision="$(gcloud run services describe "$SERVICE" --project "$PROJECT_ID" \
  --region "$REGION" --format='value(status.traffic[0].revisionName)')"
[ "$traffic_revision" = "$EXPECTED_REVISION" ] \
  || fail "unexpected active revision: $traffic_revision (expected $EXPECTED_REVISION)"
printf 'Active revision: %s\n' "$traffic_revision"

for path in /reference/health /income/health; do
  status="$(curl --silent --show-error --output /dev/null --write-out '%{http_code}' \
    --max-time 30 "${GATEWAY_BASE_URL}${path}")" \
    || fail "gateway request failed: $path"
  [ "$status" = 200 ] || fail "gateway health returned $status: $path"
  printf 'Gateway %s: %s\n' "$path" "$status"
done

for secret in "${SECRETS[@]}"; do
  policy="$(gcloud secrets get-iam-policy "$secret" --project "$PROJECT_ID" --format=json)" \
    || fail "cannot inspect IAM policy for $secret"
  count="$(printf '%s' "$policy" | python3 -c '
import json
import sys
policy = json.load(sys.stdin)
print(sum(len(binding.get("members", [])) for binding in policy.get("bindings", [])))
')"
  [ "$count" = 0 ] || fail "$secret still has $count IAM binding member(s)"
  printf 'IAM empty: %s\n' "$secret"
done

printf 'Read-only checks passed. No secret values were read.\n'
if [ "$DELETE_MODE" = false ]; then
  printf 'Nothing deleted.\n'
  exit 0
fi

[ "$CONFIRMATION" = IMP-020-REFERENCE-APPROVED ] \
  || fail 'set CONFIRM_DEFERRED_REFERENCE_SECRET_DELETE=IMP-020-REFERENCE-APPROVED'

for secret in "${SECRETS[@]}"; do
  printf 'Deleting %s\n' "$secret"
  gcloud secrets delete "$secret" --project "$PROJECT_ID" --quiet \
    || fail "deletion failed for $secret"
  if gcloud secrets describe "$secret" --project "$PROJECT_ID" >/dev/null 2>&1; then
    fail "$secret still exists after deletion"
  fi
  printf 'Deleted and verified absent: %s\n' "$secret"
done

for path in /reference/health /income/health; do
  status="$(curl --silent --show-error --output /dev/null --write-out '%{http_code}' \
    --max-time 30 "${GATEWAY_BASE_URL}${path}")" \
    || fail "post-delete gateway request failed: $path"
  [ "$status" = 200 ] || fail "post-delete gateway health returned $status: $path"
  printf 'Post-delete gateway %s: %s\n' "$path" "$status"
done

printf 'Deferred reference secret cleanup completed.\n'
