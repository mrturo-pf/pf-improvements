#!/usr/bin/env bash
# Check and optionally retire Artifact Registry packages from the completed gateway rename.
# Read-only by default. Run from an approved GCP perimeter.

set -euo pipefail

PROJECT_ID="${PROJECT_ID:-coreassistant-474022}"
REGION="${REGION:-us-central1}"
REPOSITORY="${REPOSITORY:-cloud-run-source-deploy}"
CONFIRMATION="${CONFIRM_RETIRED_GATEWAY_IMAGE_DELETE:-}"
DELETE_MODE=false

RETIRED_PACKAGES=(pf-gateway-proxy pf-svc)
ACTIVE_PACKAGE="pf-svc-gateway-proxy"

fail() {
  printf 'ERROR: %s\n' "$1" >&2
  exit 1
}

usage() {
  cat <<'EOF'
Usage:
  cleanup-imp020-retired-gateway-images.sh --check
  cleanup-imp020-retired-gateway-images.sh --delete

Required for deletion:
  CONFIRM_RETIRED_GATEWAY_IMAGE_DELETE=IMP-020-GATEWAY-IMAGES-APPROVED

This script does not bypass VPC Service Controls, IAM, VPN, or organization policy.
It deletes entire retired Artifact Registry packages, including tags and versions.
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

command -v gcloud >/dev/null 2>&1 || fail 'gcloud is required'
gcloud projects describe "$PROJECT_ID" --format='value(projectId)' >/dev/null \
  || fail 'cannot access project from this environment'

active_images=""
for service in pf-svc-reference pf-svc-income pf-svc-gateway-proxy; do
  image="$(gcloud run services describe "$service" --project "$PROJECT_ID" \
    --region "$REGION" --format='value(spec.template.spec.containers[0].image)')" \
    || fail "cannot inspect Cloud Run service: $service"
  active_images="${active_images}\n${image}"
done

printf '%s\n' "$active_images" | grep -q "/${ACTIVE_PACKAGE}@" \
  || fail "active gateway image is not from ${ACTIVE_PACKAGE}"
for package in "${RETIRED_PACKAGES[@]}"; do
  if printf '%s\n' "$active_images" | grep -q "/${package}@"; then
    fail "active service still references retired package: $package"
  fi
  gcloud artifacts packages describe "$package" --project "$PROJECT_ID" \
    --location "$REGION" --repository "$REPOSITORY" >/dev/null \
    || fail "retired package is not present or cannot be inspected: $package"
  printf 'Retired package candidate: %s\n' "$package"
done

printf 'Active gateway package: %s\n' "$ACTIVE_PACKAGE"
printf 'Read-only package checks passed.\n'

if [ "$DELETE_MODE" = false ]; then
  printf 'Nothing deleted.\n'
  exit 0
fi

[ "$CONFIRMATION" = IMP-020-GATEWAY-IMAGES-APPROVED ] \
  || fail 'set CONFIRM_RETIRED_GATEWAY_IMAGE_DELETE=IMP-020-GATEWAY-IMAGES-APPROVED'

for package in "${RETIRED_PACKAGES[@]}"; do
  printf 'Deleting package %s\n' "$package"
  gcloud artifacts packages delete "$package" \
    --project "$PROJECT_ID" \
    --location "$REGION" \
    --repository "$REPOSITORY" \
    --delete-tags \
    --quiet \
    || fail "package deletion failed: $package"
  if gcloud artifacts packages describe "$package" --project "$PROJECT_ID" \
      --location "$REGION" --repository "$REPOSITORY" >/dev/null 2>&1; then
    fail "package still exists after deletion: $package"
  fi
  printf 'Deleted and verified absent: %s\n' "$package"
done

printf 'Retired gateway package cleanup completed.\n'
