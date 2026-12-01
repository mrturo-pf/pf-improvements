# Recommendation: GCP deprecated artifact and secret residue cleanup

Date: 2026-11-29  
Status: completed; lifecycle and consumer smoke-test follow-ups deferred
Level: L

## Recommendation

Treat the active compute and identity inventory as clean for the former `pf-rates` and
`pf-payroll` names. Do not perform broad deletion. Instead, execute a narrow, evidence-led
Secret Manager reconciliation for the five candidate legacy secrets. The API-key and reference/Drive/database Secret Manager cleanup slices are complete.
Artifact Registry lifecycle, old revision retention, and consumer smoke-test follow-ups
remain operational work and must not be confused with active secret residue.

The recommended order is:

1. Freeze the read-only baseline and record the inspection timestamp.
2. Export only sanitized metadata: resource names, labels, IAM principals, versions,
   creation dates, and access-log availability. Never export secret values.
3. Confirm active Cloud Run references, workflow inputs, deployment history, rollback
   manifests, scheduled triggers, local migration scripts, and known external consumers.
4. Confirm that Secret Manager data-access audit logging is enabled and review a retention
   window appropriate to the last rename and rollback period.
5. Obtain explicit owner approval for each candidate secret independently.
6. Prefer a reversible quarantine step, such as removing obsolete IAM bindings or
   disabling use in a controlled maintenance window, before deletion where policy permits.
7. Delete only approved candidates, then validate health, export, income, and gateway
   flows through the public contract.
8. Update current deployment documentation and retain historical names only where they
   describe historical state.

## Candidate disposition

The initial candidate set was:

```text
PF_INCOME_API_KEY                # deleted
PF_RATES_GDRIVE_EXPORT_FOLDER_ID  # deleted
PF_REFERENCE_API_KEY               # deleted
PF_REFERENCE_DATABASE_URL          # deleted
PF_REFERENCE_GDRIVE_EXPORT_FOLDER_ID # deleted
```

Keep these active references unchanged unless a separate contract migration is approved:

```text
PF_SVC_INCOME_DATABASE_URL
PF_SVC_API_KEY
PF_SVC_REFERENCE_DATABASE_URL
PF_SVC_REFERENCE_GDRIVE_EXPORT_FOLDER_ID
```

## Decision gates

Cleanup must stop if any candidate is found in an active revision, deployment workflow,
rollback artifact, scheduled job, external integration, or recent authenticated access
that cannot be explained. A missing access-log row is not sufficient evidence by itself.

## Rollback

Do not delete the candidate's metadata or historical record. If a cleanup causes a
runtime or integration failure, restore the approved IAM binding or recreate the secret
from an authorized backup using the normal secret-management process; never store the
secret value in this repository.

## Cost and security impact

The inventory is read-only and has negligible cost. Removing unused secrets reduces
configuration ambiguity and attack surface. The main risk is deleting a still-required
rollback or external integration secret, which is why per-secret evidence and approval
are mandatory.
