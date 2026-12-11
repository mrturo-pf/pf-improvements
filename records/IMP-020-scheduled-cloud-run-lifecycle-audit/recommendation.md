# Recommendation: scheduled Cloud Run lifecycle audit

Date: 2026-11-29  
Status: implemented; observation pending
Level: L

## Recommendation

Implement a weekly, read-only Cloud Run lifecycle audit inside the approved GCP perimeter.
Use native Artifact Registry cleanup policies for untagged image retention and keep the
new audit focused on revision/reporting gaps.

The audit should produce a sanitized report and stop before deletion. A human must approve
any revision cleanup, after which a separately authorized, short-lived cleanup execution
may delete only the approved no-traffic revisions.

## Retention policy

Default retention should be:

- active revision;
- five additional approved rollback revisions;
- no deletion for revisions with traffic;
- no deletion for digests referenced by active or approved rollback revisions;
- no package deletion from the scheduled read-only runner.

The retention count must be configurable and reviewed when release or rollback policy
changes.

## Approval gates

The scheduled audit may automatically report and open an evidence artifact. It must not:

- delete Cloud Run revisions;
- change traffic;
- delete Artifact Registry images;
- modify IAM;
- delete secrets.

A separate approval must identify the exact service/revision list and the execution window.

## Cost and security

The cheapest viable implementation is a scheduled GitHub workflow or Cloud Scheduler
triggering an on-demand runner inside the approved perimeter. The read-only identity is
least privilege. No always-on service is needed. The cleanup execution should use a
separate identity and short-lived authorization, avoiding standing `run.admin` or broad
Artifact Registry deletion permissions.

## Rollback

The audit itself is read-only. If an approved cleanup fails, stop the batch, preserve the
report, and restore only through the documented Cloud Run rollback process. Never restore
by recreating secrets or copying credentials into evidence.
