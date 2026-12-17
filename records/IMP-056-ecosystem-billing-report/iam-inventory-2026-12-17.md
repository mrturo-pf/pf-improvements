# IMP-056 IAM inventory (contract section 6a precondition)

Recorded 2026-12-17 from read-only `gcloud` queries on the PF GCP project
after the first deploy of `pf-ops-billing` (private Cloud Run service, `us-central1`,
max instances 1, concurrency 1). Nothing was changed to produce it.

## Service policy

- `gcloud run services get-iam-policy pf-ops-billing`: no bindings. No `allUsers` and no
  `allAuthenticatedUsers` binding.
- `run.googleapis.com/invoker-iam-disabled` is not set. Ingress is `all`; IAM is the only gate.
- The project has no folder or organization above it (`get-ancestors` returns the project only).

## Holders that can invoke without a service binding (project-level roles)

| Role | Principals | Invoke | Set service IAM |
| --- | --- | --- | --- |
| `roles/owner` | the owner user | yes | yes |
| `roles/editor` | the Cloud Services and App Engine default service accounts | yes (`run.routes.invoke`) | no |
| `roles/run.admin` | deployers of pf-ops-billing, pf-svc-gateway-proxy, pf-svc-income, pf-svc-reference, pf-svc-user, plus one deleted account | yes | yes |
| `roles/run.developer` | `github-actions-deployer`, plus two deleted accounts | not checked | no (inferred from the role, not checked) |

Residual risk accepted by the owner (section 6a, G5 waived): any holder above can call
`POST /reports/daily` directly. Impact: one extra email to the fixed recipient, one query
capped at 1 GiB, SMTP quota. Nothing is returned or written.

## Billing deployer and runtime service accounts

- `pf-ops-billing-deployer`: `workloadIdentityUser` and `serviceAccountTokenCreator` for the
  repository `mrturo-pf/pf-ops-billing` only (provider condition: owner `mrturo-pf`, ref
  `refs/heads/main`, environment `GCP`); `serviceAccountTokenCreator` on itself.
- `pf-ops-billing` (runtime): `iam.serviceAccountUser` held only by the billing deployer.
- Project roles of the billing deployer: `run.admin`, `artifactregistry.writer`.

## Other findings (outside IMP-056)

- `firebase-adminsdk-fbsvc` holds `iam.serviceAccountTokenCreator` at project level, so it can
  mint tokens for any service account in the project, including the billing deployer.
- Several bindings still name deleted service accounts (`pf-gateway-proxy-deployer`,
  `pf-payroll-deployer`, `pf-rates-deployer`).

## Still open

- The proxy gets `run.invoker` from its own deploy once `BILLING_URL` is set; re-run the
  service `get-iam-policy` afterwards and confirm no other binding appeared.
