# IMP-019 approved-perimeter cleanup runbook

Use this runbook only from an approved VPC Service Controls perimeter. It intentionally
stops before deletion if any IAM binding remains or if the active runtime does not match
the canonical deployment.

## Preconditions

```bash
set -euo pipefail
PROJECT=coreassistant-474022
REGION=us-central1

EXPECTED_REVISION=$(gcloud run services describe pf-svc-income \
  --project "$PROJECT" --region "$REGION" \
  --format='value(status.traffic[0].revisionName)')
EXPECTED_SERVICE_ACCOUNT='pf-svc-income@coreassistant-474022.iam.gserviceaccount.com'

[ "$EXPECTED_REVISION" = 'pf-svc-income-00031-9h7' ]
gcloud run services describe pf-svc-income --project "$PROJECT" --region "$REGION" \
  --format='yaml(spec.template.spec.containers[].env)' \
  | grep -q 'name: PF_SVC_API_KEY'
! gcloud run services describe pf-svc-income --project "$PROJECT" --region "$REGION" \
  --format='yaml(spec.template.spec.containers[].env)' \
  | grep -Eq 'PF_SVC_INCOME_API_KEY|PF_SVC_REFERENCE_API_KEY'
```

If the revision has changed since this record, stop and refresh the evidence rather than
blindly continuing.

## IAM verification

```bash
LEGACY_SECRETS=(
  PF_INCOME_API_KEY
  PF_REFERENCE_API_KEY
  PF_SVC_INCOME_API_KEY
  PF_SVC_REFERENCE_API_KEY
)

for SECRET in "${LEGACY_SECRETS[@]}"; do
  echo "== $SECRET =="
  POLICY=$(gcloud secrets get-iam-policy "$SECRET" --project "$PROJECT" --format=json)
  BINDINGS=$(printf '%s' "$POLICY" | python3 -c '
import json, sys
policy = json.load(sys.stdin)
print(sum(len(binding.get("members", [])) for binding in policy.get("bindings", [])))
')
  [ "$BINDINGS" = 0 ] || { echo "IAM bindings remain on $SECRET"; exit 1; }
done
```

Do not delete a secret with an unexpected binding. Record the binding and stop.

## Functional observation

Run the gateway checks before deletion:

```bash
curl --fail --silent --show-error \
  https://pf-svc-88uq0qjn.uc.gateway.dev/reference/health >/dev/null
curl --fail --silent --show-error \
  https://pf-svc-88uq0qjn.uc.gateway.dev/income/health >/dev/null
```

Run the approved Sheets and Postman smoke flows using their existing local credential
resolution. Do not print, export, or commit API key values.

## Deletion gate

Deletion requires an explicit operator decision in the active change window:

```bash
: "${CONFIRM_LEGACY_SECRET_DELETE:?Set CONFIRM_LEGACY_SECRET_DELETE=IMP-019-APPROVED}"
[ "$CONFIRM_LEGACY_SECRET_DELETE" = IMP-019-APPROVED ]
```

Only after all checks pass:

```bash
for SECRET in "${LEGACY_SECRETS[@]}"; do
  gcloud secrets delete "$SECRET" --project "$PROJECT" --quiet
  gcloud secrets describe "$SECRET" --project "$PROJECT" >/dev/null 2>&1 && {
    echo "Secret still exists: $SECRET"
    exit 1
  } || true
done
```

Delete one secret at a time in the approved window and validate the gateway and consumer
flows after each deletion. Preserve command output only after sanitizing project audit
identifiers and all sensitive values.
