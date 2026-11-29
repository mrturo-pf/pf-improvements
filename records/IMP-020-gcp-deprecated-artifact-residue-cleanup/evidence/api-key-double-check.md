# IMP-020 API-key secret double-check

Date: 2026-11-29  
Mode: read-only  
Scope: `PF_INCOME_API_KEY`, `PF_REFERENCE_API_KEY`, `PF_SVC_INCOME_API_KEY`,
`PF_SVC_REFERENCE_API_KEY`, and canonical `PF_SVC_API_KEY`.

## Repository references

A fixed-name search across modules, scripts, Postman, and active configuration found no
application-code consumer of:

```text
PF_INCOME_API_KEY
PF_REFERENCE_API_KEY
PF_SVC_INCOME_API_KEY
PF_SVC_REFERENCE_API_KEY
```

The active service source models do not define these settings. `pf-svc-income` ignores
unknown environment variables through its Pydantic settings configuration, and its
current source has no API-key validation path. `pf-svc-reference` likewise documents
that API-key validation belongs to API Gateway and relies on Cloud Run IAM plus the
approved gateway/proxy path.

`PF_SVC_API_KEY` is present in client and operational surfaces including Sheets,
Postman, local integration scripts, and service documentation. It is the canonical
client/gateway key name in those contracts. That is different from proving that the
Secret Manager resource named `PF_SVC_API_KEY` is read by application code.

## Deployed Cloud Run configuration

The current service templates were inspected without reading values:

- `pf-svc-reference` has a `PF_SVC_API_KEY` Secret Manager environment reference.
- `pf-svc-income` has `PF_SVC_INCOME_API_KEY` and `PF_SVC_REFERENCE_API_KEY` Secret
  Manager environment references.
- Neither service source currently consumes those API-key environment variables.
- `pf-svc-gateway-proxy` has no Secret Manager API-key environment reference.

Therefore the two `PF_SVC_*` service secrets are configured in Cloud Run but appear
runtime-unused by the current application code. The two non-`SVC` secrets are not
referenced by current Cloud Run templates or active repository configuration.

## Interpretation

The hypothesis is directionally correct but needs one distinction:

- The four listed secrets are likely obsolete runtime configuration and can be
  candidates for retirement after the normal owner/rollback checks.
- `PF_SVC_API_KEY` is the canonical client-facing key variable for gateway/Sheets/Postman
  contracts.
- Replacing the four Secret Manager resources with the `PF_SVC_API_KEY` Secret Manager
  resource is **not automatically required**, because current backend code authenticates
  through API Gateway/Cloud Run IAM rather than reading these environment variables.
- If the intended architecture is one shared client key, the migration should update the
  gateway/client contract deliberately and validate it; it should not merely relabel
  unrelated Secret Manager bindings.

## Boundary validation

The active API Gateway `pf-svc` points to the current configuration and exposes the
reference and income health routes. Read-only IAM inspection showed the gateway/proxy
identities have `roles/run.invoker` on the backend services, while direct unauthenticated
requests to all three Cloud Run URLs returned `403`. Public gateway health requests to
both `/reference/health` and `/income/health` returned `200`.

The gateway proxy source explicitly strips the public `X-API-Key` before forwarding and
uses Google identity tokens for backend calls. Sheets, Postman, and local integration
surfaces use the canonical `PF_SVC_API_KEY` contract. This validates the API Gateway /
Cloud Run IAM boundary for the inspected routes; it does not authorize deletion of
secrets or removal of current IAM bindings yet.

## Evidence limitation

Secret Manager Data Access audit logging is not explicitly configured at project level,
so the absence of `AccessSecretVersion` rows cannot prove non-use. Current and deleted IAM
principals remain on some candidate policies. No secret values were accessed or stored.

## Recommended disposition

1. Do not create replacement bindings from the four candidates to `PF_SVC_API_KEY`.
2. Confirm the API Gateway consumer key and client contract are the sole intended
   authentication boundary.
3. Remove unused `PF_SVC_INCOME_API_KEY` and `PF_SVC_REFERENCE_API_KEY` environment
   references from Cloud Run only in a reviewed deployment change, if no rollback needs
   them.
4. Remove stale IAM bindings and retire the four candidate Secret Manager resources
   individually after owner approval and rollback validation.
5. Preserve `PF_SVC_API_KEY` wherever the client/gateway contract explicitly requires it.
