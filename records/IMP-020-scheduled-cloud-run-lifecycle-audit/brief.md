# Brief: scheduled Cloud Run lifecycle audit

Date: 2026-11-29  
Status: implemented; observation pending
Level: L  
Scope: weekly read-only lifecycle audit for Cloud Run revisions and Artifact Registry candidates.

## Objective

Keep the PF GCP runtime clean without granting an unattended robot destructive production
permissions. Create a scheduled weekly audit that reports stale Cloud Run revisions and
candidate images/packages, validates active digests and public health, and requires explicit
approval before deleting revisions.

## Proposed behavior

The audit must:

1. list no-traffic Cloud Run revisions outside the approved retention set;
2. list candidate Artifact Registry images and packages;
3. compare candidates with active and approved rollback digests;
4. run public Gateway health checks;
5. publish sanitized evidence and a report;
6. stop before destructive deletion unless an explicit approval gate is satisfied.

Artifact Registry cleanup policies remain the native automated control. This improvement
focuses on Cloud Run revision retention and cross-resource reporting.

## Non-objectives

- Do not delete secrets automatically.
- Do not grant broad IAM roles to a scheduled job.
- Do not delete active revisions, traffic targets, active image digests, or approved
  rollback artifacts.
- Do not store credentials, API key values, production payloads, or unsanitized logs.

## Acceptance criteria

1. The audit runs weekly from an approved scheduler/workflow identity.
2. The report identifies service, revision, age, traffic, image digest, retention reason,
   and deletion eligibility without sensitive values.
3. Active and approved rollback digests are never reported as deletable.
4. Gateway health checks pass or clearly fail with an actionable report.
5. The default mode is read-only and requires no destructive IAM permission.
6. Any deletion path requires explicit human approval and a separate monitored execution.
7. Cost, retention, rollback, and failure behavior are documented.
