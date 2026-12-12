# Income ownership enforcement evidence

Date: 2026-12-11
Scope: correction of the income user-ownership gap found while documenting the income
authentication contract, and the post-deploy verification.

This artifact contains no credentials, tokens, identity data, or payloads.

## Finding

While updating `pf-svc-income` documentation, the actual code contradicted the recorded
state of the IMP-021 plan:

- `enforce_user_context` was defined and unit-tested but never installed in the app
  (`git log -S` shows only the commit that added the function and its tests).
- The Cloud Run environment of `pf-svc-income` contained only `FINANCIAL_DATA_HTTP_PROXY`,
  `PF_SVC_INCOME_DATABASE_URL`, and `PF_SVC_REFERENCE_URL`: no `AUTH_MODE`.
- Repositories filtered by user only when a user id was set. The transactional dependencies
  built repositories without one, so imports, deletes, and employer/contract create, update,
  and delete ran unscoped. `delete_employers`, `delete_contracts`, and `delete_periods`
  selected by id without a user filter, so a user could update or delete another user's rows
  by id even behind the proxy.
- Some inserts did not set the NOT NULL `USER_ID`, and the ORM declared the column nullable.
- Every ORM template write returned a 500 on real PostgreSQL (`NoReferencedTableError`).

Reading the Cloud Logging entries for `pf-svc-income` from 2026-12-03 onward returned no 5xx
responses and no POST, PUT, or DELETE requests. That is consistent with the write paths not
having been used since the cutover; it does not prove that no cross-user access happened.

## Remediation

| PR | Change |
| --- | --- |
| `pf-db` #53 | `db/01_schema.sql` synchronized with migrations 0026-0029 (the `USR_*` tables and the NOT NULL `USER_ID` columns; `INC_PAY_CONCEPT` stays global). No new migration. |
| `pf-svc-income` #65 | Strict user-id dependency; mandatory user id in every repository; scoped lock, read, update, and delete; `USER_ID` set on every insert; ORM aligned with migration 0028; real-PostgreSQL cross-user and insert tests (33 new tests failed against the old code). |
| `pf-svc-income` #66 | Fail-closed middleware on every path except `/health` and the documentation routes; exactly one valid `X-PF-User-ID` and one `X-PF-User-Status`; `401 USER_CONTEXT_REQUIRED` or `403 USER_DISABLED`; `AUTH_MODE` and `LEGACY_ONLY` removed. |
| `pf-postman` #32 | Local runners send the trusted headers (loopback only); GCP unchanged. |
| `pf-svc-reference` #40 | Documentation no longer describes the retired API key. |

Compatibility was checked before merging: the proxy sends one numeric `X-PF-User-ID` and
`X-PF-User-Status: ACTIVE` exactly, and it already rejects non-`ACTIVE` users itself. Cloud Run
probes and the deploy smoke test use `/health`, which stays public.

## Post-deploy verification (read-only)

- `pf-svc-income` revision `00080` serves 100% of traffic and is `Ready`; the `Deploy to Cloud
  Run` run on `main` completed successfully. No service has an `AUTH_MODE` variable.
- Without credentials through API Gateway: `/health` returns `200`; `/user/workspaces`,
  `/income/payroll`, and `/reference/monetary-units` return `401`; `/income/health` and
  `/reference/health` return `404`.
- With a valid user token through API Gateway: `/reference/monetary-units` and
  `/user/workspaces` returned `200`. The first `/income/payroll` call after the deploy returned
  a gateway `504` on a cold start: the proxy answered `200` after about 28 s and income
  answered `200` after about 21 s, so the request passed the new middleware and the gateway
  deadline was exceeded by the combined cold-start latency. The income logs for the revision
  show no `user_context_rejected` events and no errors.
- The native startup and liveness probes on `/health` succeeded for the new revision.

## Not verified

- A direct request to the private income service without user headers (expected `401
  USER_CONTEXT_REQUIRED`) was not run: the operator account is not an authorized invoker of the
  service and impersonation of its deployer was refused. The behavior is covered by the
  automated tests only.
- A retry of `/income/payroll` once the instance is warm was not recorded.

## Observations (not changed here)

- Cold-start latency of `pf-svc-income` is close to the 30-second gateway deadline. The HTTP
  startup probe polls every 5 seconds and may add up to that much to a cold start compared with
  the previous TCP probe; this is a hypothesis to measure before tuning.
- `pf-svc-income` and `pf-svc-reference` still list invokers beyond the proxy identity: the API
  Gateway service account and a deleted service account. Cleanup is a separate, authorized
  operation.
- `INC_EMPLOYER.name` and `INC_PAY_PDF_TEMPLATE.template_id` are globally unique, which is
  tracked as IMP-034.

## Corrections (later on 2026-12-11)

- The operator account **can** invoke the private income service. The earlier failure to obtain a
  token came from using `--audiences`, an option that is only valid for service-account credentials.
  The direct verification was then run; see `income-direct-fail-closed-2026-12-11.md`.
- The gateway had **no** backend deadline (not 30 seconds): every API config created since
  2026-12-03 omitted it, so API Gateway applied its default of about 15 seconds. It was restored
  (`pf-svc-common` PR #80); see `ordered-end-to-end-run-2026-12-11.md`.
