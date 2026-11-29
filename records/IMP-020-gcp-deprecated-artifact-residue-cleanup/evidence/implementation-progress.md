# IMP-020 implementation progress

Date: 2026-11-29

## Completed

- API Gateway boundary validation completed.
- Public gateway health returned `200` for reference and income.
- Direct unauthenticated Cloud Run requests returned `403` for reference, income, and
  gateway proxy.
- `pf-svc-reference` was redeployed through its current shared workflow and now has no
  legacy API-key secret references in the active template.

## In progress

`pf-svc-income` still had these active template references at the beginning of this
slice:

```text
PF_SVC_INCOME_API_KEY
PF_SVC_REFERENCE_API_KEY
```

The repository workflow was pinned to an older `pf-svc-common` reusable workflow. A
branch was created with the workflow pin updated to the secret-reconciliation commit and
with `workflow_dispatch` enabled:

```text
Repository: mrturo-pf/pf-svc-income
Branch: chore/reconcile-api-key-secret-refs
Commit: cfc553b
Pull request: https://github.com/mrturo-pf/pf-svc-income/pull/37
```

Pre-commit and pre-push checks passed. Pull request checks passed, but the pull request
is currently blocked by repository branch-protection requirements and has not been
merged. Therefore no production deployment was triggered for this change.

## Next gate

Merge PR #37 through the repository's protected-main process, then run/monitor the
resulting deployment and verify the active `pf-svc-income` template contains the
canonical `PF_SVC_API_KEY` reference and no `PF_SVC_INCOME_API_KEY` or
`PF_SVC_REFERENCE_API_KEY` references. Only after that validation may IAM cleanup and
per-secret retirement continue.
