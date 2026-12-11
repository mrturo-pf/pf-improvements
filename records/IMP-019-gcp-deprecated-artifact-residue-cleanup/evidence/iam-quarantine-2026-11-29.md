# IMP-019 legacy API-key IAM quarantine — 2026-11-29

## Action completed

After the successful `pf-svc-income` deployment and health validation, Secret Manager IAM
bindings were removed from the four API-key legacy resources:

```text
PF_INCOME_API_KEY
PF_REFERENCE_API_KEY
PF_SVC_INCOME_API_KEY
PF_SVC_REFERENCE_API_KEY
```

Removed principals included the current reference/income runtime and deployer identities
where they were still attached, plus deleted `pf-rates` principals and viewer bindings.
No secret values or versions were read or changed.

## Validation

Immediately after the IAM changes:

```text
API Gateway /reference/health → 200
API Gateway /income/health    → 200
```

The active `pf-svc-income` revision remains the canonical revision with
`PF_SVC_API_KEY`; no legacy API-key secret reference was reintroduced.

A subsequent metadata-only verification query was intermittently blocked by the
project's VPC Service Controls policy. The successful `remove-iam-policy-binding`
responses are retained in the operator session; rerun policy verification from an
approved perimeter before deleting any secret.

## Safety status

- Secret resources retained.
- Secret versions retained.
- Active services unaffected.
- Legacy IAM access quarantined.
- No production traffic rollback required.

## Next gate

From an approved VPC Service Controls perimeter:

1. Verify all four policies are empty or contain only explicitly approved principals.
2. Observe the services and integrations for the agreed window.
3. Obtain per-secret deletion approval.
4. Delete each secret individually and validate the public gateway plus Sheets/Postman
   consumers after each deletion.
