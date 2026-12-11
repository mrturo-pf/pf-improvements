#!/usr/bin/env bash
# Reconcile and optionally retire IMP-019 legacy API-key secrets.
#
# Run from an approved VPC Service Controls perimeter. This script never reads or
# prints secret values. It performs a read-only check by default; deletion requires
# both --delete and an explicit confirmation environment variable.

set -euo pipefail

PROJECT_ID="${PROJECT_ID:-coreassistant-474022}"
REGION="${REGION:-us-central1}"
INCOME_SERVICE="${INCOME_SERVICE:-pf-svc-income}"
EXPECTED_REVISION="${EXPECTED_REVISION:-pf-svc-income-00031-9h7}"
GATEWAY_BASE_URL="${GATEWAY_BASE_URL:-https://pf-svc-88uq0qjn.uc.gateway.dev}"
CONFIRMATION="${CONFIRM_LEGACY_SECRET_DELETE:-}"
DELETE_MODE=false

LEGACY_SECRETS=(
  PF_INCOME_API_KEY
  PF_REFERENCE_API_KEY
  PF_SVC_INCOME_API_KEY
  PF_SVC_REFERENCE_API_KEY
)

usage() {
  cat <<'EOF'
Usage:
  cleanup-imp019-legacy-api-key-secrets.sh [--check]
  cleanup-imp019-legacy-api-key-secrets.sh --delete

Environment overrides:
  PROJECT_ID, REGION, INCOME_SERVICE, EXPECTED_REVISION, GATEWAY_BASE_URL
  CONFIRM_LEGACY_SECRET_DELETE=IMP-019-APPROVED   # required with --delete

The script must run from an approved VPC Service Controls perimeter. It does not bypass
VPC Service Controls, VPN requirements, IAM, or organization policy.
EOF
}

fail() {
  printf 'ERROR: %s\n' "$1" >&2
  exit 1
}

require_command() {
  command -v "$1" >/dev/null 2>&1 || fail "required command not found: $1"
}

while (($# > 0)); do
  case "$1" in
    --check)
      ;;
    --delete)
      DELETE_MODE=true
      ;;
    --help|-h)
      usage
      exit 0
      ;;
    *)
      usage >&2
      fail "unknown argument: $1"
      ;;
  esac
  shift
done

require_command gcloud
require_command curl
require_command python3

if ! gcloud auth list --filter=status:ACTIVE --format='value(account)' \
  --project "$PROJECT_ID" | grep -q .; then
  fail "no active gcloud identity is available for $PROJECT_ID"
fi

if ! gcloud projects describe "$PROJECT_ID" --format='value(projectId)' >/dev/null; then
  fail "cannot access project metadata; check the approved perimeter and IAM"
fi

printf 'Project: %s\n' "$PROJECT_ID"
printf 'Mode: %s\n' "$([ "$DELETE_MODE" = true ] && echo delete || echo check)"

service_env="$(gcloud run services describe "$INCOME_SERVICE" \
  --project "$PROJECT_ID" --region "$REGION" \
  --format='yaml(status.traffic,spec.template.spec.containers[].env)')" \
  || fail "cannot inspect Cloud Run service; check VPC Service Controls"

printf '%s\n' "$service_env" | grep -q 'name: PF_SVC_API_KEY' \
  || fail "active income template does not contain PF_SVC_API_KEY"
if printf '%s\n' "$service_env" | grep -Eq \
  'PF_SVC_INCOME_API_KEY|PF_SVC_REFERENCE_API_KEY'; then
  fail "active income template still contains a legacy API-key reference"
fi

traffic_revision="$(gcloud run services describe "$INCOME_SERVICE" \
  --project "$PROJECT_ID" --region "$REGION" \
  --format='value(status.traffic[0].revisionName)')"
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

for secret in "${LEGACY_SECRETS[@]}"; do
  printf 'Checking IAM policy: %s\n' "$secret"
  policy="$(gcloud secrets get-iam-policy "$secret" --project "$PROJECT_ID" --format=json)" \
    || fail "cannot inspect IAM policy for $secret; run from an approved perimeter"
  bindings="$(printf '%s' "$policy" | python3 -c '
import json
import sys
policy = json.load(sys.stdin)
print(sum(len(item.get("members", [])) for item in policy.get("bindings", [])))
')"
  [ "$bindings" = 0 ] || fail "$secret still has $bindings IAM binding member(s)"
done

printf 'Read-only checks passed. No secret values were read.\n'

if [ "$DELETE_MODE" = false ]; then
  printf 'Nothing deleted. Re-run with --delete and CONFIRM_LEGACY_SECRET_DELETE=IMP-019-APPROVED.\n'
  exit 0
fi

[ "$CONFIRMATION" = IMP-019-APPROVED ] \
  || fail 'set CONFIRM_LEGACY_SECRET_DELETE=IMP-019-APPROVED to authorize deletion'

printf 'Deleting legacy secrets one at a time...\n'
for secret in "${LEGACY_SECRETS[@]}"; do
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

printf 'IMP-019 legacy secret cleanup completed.\n'
