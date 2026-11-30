# Plan: scheduled Cloud Run lifecycle audit

Date: 2026-11-29  
Status: proposed  
Level: L  
Approved: artifact preparation requested; implementation requires separate approval.

## 1. Design and ownership

- [ ] Confirm the weekly schedule and maintenance timezone.
- [x] Select the runner: Cloud Scheduler invoking an on-demand Cloud Run Job inside the
      approved perimeter.
- [ ] Define the approved VPC Service Controls execution perimeter.
- [ ] Create a dedicated read-only audit identity.
- [ ] Document the separate cleanup identity and approval authority.
- [ ] Set the retention count and rollback-window policy.

## 2. Audit implementation

- [ ] List Cloud Run services, revisions, traffic, creation timestamps, and image digests.
- [ ] List Artifact Registry packages, versions, tags, and cleanup-policy state.
- [ ] Compare active and approved rollback digests with candidate images.
- [ ] Classify each revision/image as active, rollback, retained, candidate, or unknown.
- [ ] Run Gateway `/reference/health` and `/income/health` checks without storing keys.
- [ ] Generate a sanitized Markdown/JSON report with run ID and failures.
- [ ] Store evidence in the approved improvement/evidence destination.

## 3. Approval workflow

- [ ] Open or update a coordination Issue with the report link.
- [ ] Require explicit approval listing exact deletion candidates.
- [ ] Require a maintenance window and rollback owner.
- [ ] Keep the scheduled audit read-only even when cleanup is approved.
- [ ] Use a separate manually triggered cleanup workflow for approved revisions only.

## 4. Validation

- [ ] Verify the audit runs weekly and fails loudly when perimeter access is unavailable.
- [ ] Verify active traffic revisions are never candidates.
- [ ] Verify approved rollback digests are never candidates.
- [ ] Verify no secrets, headers, credentials, or raw payloads enter reports.
- [ ] Verify Gateway health after any approved cleanup.
- [ ] Verify Artifact Registry native policies remain active.
- [ ] Measure execution time and cost for one month.

## 5. Rollback

The audit has no mutation rollback because it is read-only. For approved cleanup, stop on
the first failure, preserve the report, and use the existing Cloud Run revision rollback
process. Never grant the scheduled audit identity destructive permissions to simplify
recovery.

## Delivery order

1. Approve design and identity boundaries.
2. Implement the read-only audit.
3. Run it manually and inspect reports.
4. Schedule weekly execution.
5. Observe for one month.
6. Decide separately whether to implement an approval-gated cleanup workflow.
