# Plan: scheduled Cloud Run lifecycle audit

Date: 2026-11-29  
Status: implemented; observation pending
Level: L  
Approved: implementation authorized; formal closure remains gated by the observation window.

## 1. Design and ownership

- [x] Confirm the weekly schedule and maintenance timezone: Monday 03:00
      `America/Santiago`.
- [x] Select the runner: Cloud Scheduler invoking an on-demand Cloud Run Job inside the
      approved perimeter.
- [x] Define the approved VPC Service Controls execution perimeter.
- [x] Create a dedicated read-only audit identity.
- [x] Document the separate cleanup identity and approval authority.
- [x] Set the retention count and rollback-window policy.

## 2. Audit implementation

- [x] List Cloud Run services, revisions, traffic, creation timestamps, and image digests.
- [x] List Artifact Registry packages, versions, tags, and cleanup-policy state.
- [x] Compare active and approved rollback digests with candidate images.
- [x] Classify each revision/image as active, rollback, retained, candidate, or unknown.
- [x] Run Gateway `/reference/health` and `/income/health` checks without storing keys.
- [x] Generate a sanitized Markdown/JSON report with run ID and failures.
- [x] Store evidence in the approved improvement/evidence destination.

## 3. Approval workflow

- [-] Open or update a coordination Issue with the report link. — *Not done: No Issue with the report link.*
- [-] Require explicit approval listing exact deletion candidates. — *Not done: Cleanup approval workflow not implemented.*
- [-] Require a maintenance window and rollback owner. — *Not done: Cleanup approval workflow not implemented.*
- [-] Keep the scheduled audit read-only even when cleanup is approved. — *Not done: Cleanup workflow not implemented.*
- [-] Use a separate manually triggered cleanup workflow for approved revisions only. — *Not done: Cleanup workflow not implemented.*

## 4. Validation

- [x] Verify the audit runs manually through the Scheduler target and fails when perimeter
      access is unavailable.
- [x] Verify active traffic revisions are never candidates.
- [x] Verify approved rollback digests are never candidates.
- [x] Verify no secrets, headers, credentials, or raw payloads enter reports.
- [x] Verify Gateway health after any approved cleanup.
- [x] Verify Artifact Registry native policies remain active.
- [-] Measure execution time and cost for one month. — *Not done: Only one run so far (2026-11-30); one month not elapsed.*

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
