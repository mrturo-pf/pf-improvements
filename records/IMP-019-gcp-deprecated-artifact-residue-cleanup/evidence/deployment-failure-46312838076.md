# IMP-019 deployment failure analysis — run 46312838076

Date: 2026-11-29  
Repository: `pf-svc-income`

## Failure

The deployment passed test, build, image push, and Cloud Run service creation. Traffic
promotion failed because the new revision could not access the canonical Secret Manager
resource:

```text
Revision: pf-svc-income-00030-zdc
Reason: SecretsAccessCheckFailed
Service account: pf-svc-income
Secret: PF_SVC_API_KEY
```

The previous revision remained at 100% traffic. No production traffic was moved to the
failed revision.

## Root cause

The workflow correctly removed the legacy income/reference API-key secret mappings and
attempted to inject the canonical `PF_SVC_API_KEY`. The runtime service account did not
yet have `roles/secretmanager.secretAccessor` on that secret.

The deployer itself should not receive Secret Manager administrator permissions merely to
repair runtime IAM. This confirms the least-privilege design in shared workflow PR #53.

## Remediation performed

The runtime service account was granted the narrowly scoped accessor role on
`PF_SVC_API_KEY`. No secret value was read or changed, and no legacy secret was deleted.

The failed revision is not automatically retried after IAM changes. A new deployment
revision must be created after the corrected workflow is merged and run.

## Current state

- Service template contains the canonical `PF_SVC_API_KEY` mapping.
- Legacy `PF_SVC_INCOME_API_KEY` and `PF_SVC_REFERENCE_API_KEY` mappings are absent from
  the newly created template.
- Previous revision remains serving 100% traffic.
- Shared workflow correction is pending in PR #53.
- Income setup/documentation follow-up is pending in PR #38.

## Next validation

After PR #38 is merged, run and monitor the exact deployment run. Confirm:

1. a new revision reaches `Ready=True`;
2. traffic moves only to that revision;
3. public `/income/health` remains successful through API Gateway;
4. direct unauthenticated Cloud Run access remains denied;
5. the active template contains `PF_SVC_API_KEY` and no legacy API-key references.
