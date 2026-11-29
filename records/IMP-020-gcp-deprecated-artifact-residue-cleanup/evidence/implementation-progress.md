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

## Deployment closure checkpoint

PR #53 and PR #38 were subsequently merged. Deployment run `46313881825` completed
successfully. The active service now has:

- revision `pf-svc-income-00031-9h7` at 100% traffic;
- `PF_SVC_API_KEY` as the only API-key secret reference;
- no `PF_SVC_INCOME_API_KEY` or `PF_SVC_REFERENCE_API_KEY` reference;
- public gateway `/income/health` returning `200`;
- direct unauthenticated Cloud Run access returning `403`.

## Next gate

Run the approved observation and consumer-validation window. Then remove stale IAM
bindings from the four legacy Secret Manager resources and retire those resources
individually, with per-secret approval and sanitized post-change evidence.
