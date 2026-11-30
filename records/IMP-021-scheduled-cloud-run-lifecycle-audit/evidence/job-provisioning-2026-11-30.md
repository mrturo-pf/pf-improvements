# IMP-021 Cloud Run Job provisioning checkpoint — 2026-11-30

## Provisioned resources

The perimeter-resident audit identity and job were provisioned:

```text
Service account: pf-cloud-run-lifecycle-auditor@coreassistant-474022.iam.gserviceaccount.com
Cloud Run Job:   pf-cloud-run-lifecycle-audit
Region:          us-central1
```

The auditor has read-only `roles/run.viewer`, `roles/artifactregistry.reader`, and
`roles/serviceusage.serviceUsageConsumer`. No destructive IAM role was granted.

## Container

The audit image was built locally and pushed to:

```text
us-central1-docker.pkg.dev/coreassistant-474022/cloud-run-source-deploy/pf-cloud-run-lifecycle-audit:20261130-v5
```

## Execution result

The first manual executions failed before producing the audit report with a generic Cloud
Run Job container startup/non-zero-exit result. The image was iterated to include Python
and to expose Cloud Run metadata credentials to gcloud. The job remains unscheduled until
execution succeeds in the approved perimeter.

No production traffic, IAM bindings, secrets, images, packages, or revisions were changed
by the failed audit executions. The existing local audit script continues to pass from the
operator environment.

## Next diagnostic gate

Inspect the job from the approved perimeter with a minimal metadata/auth diagnostic, then
rerun the audit. The likely remaining boundary is Cloud Run Job access to the metadata
server or service perimeter egress, not audit logic.
