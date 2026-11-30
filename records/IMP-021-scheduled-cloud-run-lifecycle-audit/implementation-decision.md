# IMP-021 implementation decision

Date: 2026-11-30  
Decision: use an on-demand Cloud Run Job invoked by Cloud Scheduler inside the approved
VPC Service Controls perimeter.

## Rationale

A GitHub-hosted runner cannot reliably reach the protected GCP APIs because the project
uses VPC Service Controls. The `pf-improvements` repository has no self-hosted runner, so
a scheduled GitHub workflow would either fail outside the perimeter or require a new
runner platform.

A Cloud Run Job is the cheapest viable perimeter-resident runner:

- scale-to-zero/on-demand execution;
- dedicated read-only service account;
- Cloud Scheduler weekly trigger;
- no always-on service;
- sanitized report written to an approved destination;
- explicit approval remains outside the job for destructive cleanup.

## Proposed resources

```text
Cloud Run Job:       pf-cloud-run-lifecycle-audit
Scheduler:           pf-cloud-run-lifecycle-weekly
Service account:     pf-cloud-run-lifecycle-auditor
Region:              us-central1
Schedule:            weekly, operator-approved timezone
```

The job must use the existing audit script, receive the project and region through
non-secret configuration, and never receive Secret Manager values or destructive IAM.

## Guardrails

- Job service account: read-only Cloud Run and Artifact Registry permissions only.
- No `run.admin`, Secret Manager admin, Artifact Registry delete, or IAM mutation roles.
- Health checks use public Gateway URLs and do not require API-key values.
- Reports contain resource names, digests, ages, traffic, policy state, and status only.
- A separate manually approved workflow handles any revision deletion.

## Cost

The design uses one weekly on-demand job and one scheduler invocation. It avoids an
always-on service and does not add a permanently provisioned runner. Exact Cloud Scheduler
and Cloud Run Job charges must be confirmed during implementation; the expected volume is
negligible compared with persistent compute.

## Current blocker

Implementation requires provisioning the job, service account, scheduler, perimeter
allowance, and report destination. This is an infrastructure change separate from the
read-only script and must be executed with the owner-approved GCP change process.
