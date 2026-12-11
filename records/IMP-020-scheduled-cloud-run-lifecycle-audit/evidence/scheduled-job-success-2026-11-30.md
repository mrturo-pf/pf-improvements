# IMP-020 scheduled audit deployment — 2026-11-30

## Provisioned controls

```text
Cloud Run Job:  pf-cloud-run-lifecycle-audit
Scheduler:      pf-cloud-run-lifecycle-weekly
Schedule:       0 3 * * 1
Timezone:       America/Santiago
Audit identity: pf-cloud-run-lifecycle-auditor@coreassistant-474022.iam.gserviceaccount.com
Scheduler SA:   pf-lifecycle-sched@coreassistant-474022.iam.gserviceaccount.com
```

The audit identity has read-only Cloud Run and Artifact Registry permissions. The
scheduler identity has only `roles/run.invoker` on the audit job.

## Validation

The Scheduler HTTP target was corrected to the Cloud Run Jobs v2 API with an OAuth token.
A manual Scheduler run returned HTTP `200` and created:

```text
Execution: pf-cloud-run-lifecycle-audit-lbtvf
Result: success
```

The job produced the normal read-only audit report and did not mutate traffic, IAM,
secrets, images, packages, or revisions.

## Safety

The scheduler invokes only the audit job. There is no automatic deletion path. Any
cleanup continues to require a separate approved command.
