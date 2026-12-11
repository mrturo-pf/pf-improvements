# IMP-019 implementation checkpoint — 2026-11-29

## Deployment result

PR #37 in `pf-svc-income` merged to protected `main`:

```text
https://github.com/mrturo-pf/pf-svc-income/pull/37
```

The resulting deployment run `46311598281` passed test and build stages but stopped
before Cloud Run deployment in the legacy shared workflow's IAM reconciliation step.
No new Cloud Run revision was created by that failed run.

The failure confirms the review finding: `pf-svc-income-deployer` does not have
`roles/secretmanager.admin`, and the deploy workflow must not mutate Secret Manager IAM.

## Corrective changes prepared

Shared workflow PR:

```text
https://github.com/mrturo-pf/pf-svc-common/pull/53
commit: 41f00302f1250ca615fc996bc0bb0a1c6dff13c6
```

It removes the duplicate `PF_SVC_API_KEY` mapping and removes deployer-side IAM
mutation. Runtime IAM remains the responsibility of the dedicated setup process.

Income follow-up PR:

```text
https://github.com/mrturo-pf/pf-svc-income/pull/38
```

It pins both deployment/setup workflows to the corrective shared commit and documents
manual deployment controls. Its checks pass. The PR is waiting on the protected-main
merge requirements.

## Safety status

No Secret Manager binding or secret was deleted. No direct Cloud Run update was issued.
The failed production workflow stopped before image push/deployment. The active income
service therefore still requires a successful deployment from the corrected workflow
before legacy runtime secret references can be removed.
