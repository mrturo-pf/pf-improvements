# Plan: GCP deprecated artifact and secret residue cleanup

Date: 2026-11-29  
Status: cleanup and consumer validation completed; audit-log review deferred
Level: L  
Approved: preparation of this plan was requested by the owner; destructive cleanup remains separately gated.

## 1. Baseline and ownership

- [x] Record the project and read-only inventory scope.
- [x] Inventory Cloud Run services, revisions, jobs, Artifact Registry repositories,
      API Gateway resources, service accounts, Secret Manager names, and Cloud SQL.
- [x] Capture active Cloud Run Secret Manager references without values.
- [x] Classify historical repository/improvement references separately from live GCP
      resources.
- [x] Assign an owner and expected retention decision to the three non-API-key
      candidates; owner approved deletion after the IAM quarantine check.

## 2. Consumer reconciliation

For each candidate secret:

- [x] Search all active deployment workflows and reusable workflow inputs.
- [x] Search service configuration, scripts, scheduled triggers, and rollback manifests.
- [x] Inspect current and rollback Cloud Run revisions for secret references.
- [x] Check API Gateway, Apps Script/Sheets, Postman, and approved external integration
      contracts where applicable. Gateway, Postman, and live Apps Script export validation
      passed.
- [x] Review IAM bindings and service-account access.
- [-] Review Secret Manager data-access logs after confirming audit-log coverage and
      retention; VPC Service Controls blocked this review from the local environment. — *Not done: Blocked by VPC Service Controls; no data-access audit config.*
- [x] Record a sanitized per-secret disposition: active, compatibility, historical, or
      unreferenced.

## 3. Safe cleanup gate

No deletion may proceed until:

- [x] Every deleted Secret Manager candidate has an explicit owner decision; lifecycle
      items remain deferred.
- [x] No active or approved rollback consumer remains for all seven deleted legacy
      Secret Manager candidates; the active replacement names remain in service.
- [x] A rollback procedure exists without placing secret values in Git.
- [x] The maintenance window and validation checks are defined.
- [x] The owner explicitly approves the destructive command for all seven Secret Manager
      resources and the retired Artifact Registry/revision cleanup.

## 4. Execute approved cleanup

Only for individually approved candidates:

- [x] Save sanitized pre-change metadata and IAM evidence.
- [x] Remove obsolete IAM access or apply the approved quarantine step first, where
      supported by policy.
- [x] Delete all seven legacy Secret Manager secrets only after the quarantine/observation
      gate passed.
- [x] Confirm all seven resources are absent and no active service template changed
      unexpectedly.
- [x] Validate gateway health, reference health, income health, and the affected export
      or integration path. Gateway/reference/income health passed; export integration
      remains outside this execution window.
- [x] Save sanitized post-change evidence.

## 5. API-key consolidation sequence

This sequence is the required order for the four API-key secret candidates. It is
separate from the generic cleanup checklist so that a future implementation cannot
accidentally delete a secret before removing its runtime reference and validating the
consumer contract.

1. [x] Confirm API Gateway is the only production API-key validation boundary, including
       gateway configuration, Cloud Run IAM, Sheets, Postman, and direct-service policy.
2. [x] Remove `PF_SVC_INCOME_API_KEY` and `PF_SVC_REFERENCE_API_KEY` from the active
       Cloud Run templates through a normal reviewed deployment; do not replace them with
       unrelated Secret Manager bindings.
3. [x] Remove only IAM bindings proven unnecessary, beginning with deleted legacy
       principals and then current principals after rollback review.
4. [x] Observe and validate API Gateway, `pf-svc-reference`, `pf-svc-income`, Sheets, and
       Postman using the canonical `PF_SVC_API_KEY` contract where applicable.
5. [x] Delete `PF_INCOME_API_KEY`, `PF_REFERENCE_API_KEY`, `PF_SVC_INCOME_API_KEY`, and
       `PF_SVC_REFERENCE_API_KEY` individually, only after per-secret approval and the
       validation window pass.
6. [x] Retain `PF_SVC_API_KEY` for consumers that explicitly require the canonical
       client/gateway contract; do not delete or repurpose it as a backend compatibility
       secret without a separate contract decision.

## 6. Documentation and registry cleanup

- [x] Update current workflow comments and operational documentation so they do not
      instruct operators to recreate obsolete API-key secret names.
- [x] Preserve old names in historical records when they describe past state.
- [x] Add explicit historical annotations where a retained old name could be mistaken for
      an active resource.
- [x] Apply and document cleanup policies for `pf-svc-reference`, `pf-svc-income`, and
      `cloud-run-source-deploy` after retired package ownership was resolved. Retired
      gateway packages were separately verified and deleted.
- [x] Review old Cloud Run revisions after the approved rollback window and retain six
      per service. Older no-traffic revisions were deleted; active traffic remained intact.

## Validation gates

- [x] Static search finds no obsolete API-key secret name in current executable deployment
      paths.
- [x] Current Cloud Run services still reference only approved current secret names.
- [x] Public API Gateway `/reference/health` and `/income/health` pass.
- [x] Representative authenticated reference and income requests pass through the
      canonical Postman GCP smoke workflow without exposing credentials or payloads.
- [x] Export/Sheets integration validation passes after the Apps Script
      `PF_SVC_API_KEY` property was corrected.
- [x] No old-name Cloud Run service, registry repository, service account, or gateway is
      present in the final active-resource inventory.
- [x] The final record contains sanitized evidence and per-resource disposition.

## Rollback

If validation fails, stop further cleanup and restore the last approved IAM binding or
secret from the authorized recovery process. Do not rewrite history, commit secret values,
or delete historical evidence.

## Delivery order

1. Consumer and logging reconciliation.
2. Per-secret owner decisions.
3. Approved quarantine and observation.
4. Individually approved deletion.
5. Runtime and integration validation.
6. Documentation and lifecycle-policy cleanup.
7. Final sanitized inventory and closure decision.
8. Continue consumer smoke coverage and audit-log review through IMP-020/operational follow-up.
