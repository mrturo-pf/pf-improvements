# IMP-056 evidence: negative cases, criteria 2 and 3 (2026-12-18)

Scope: live checks run 2026-12-18 about 10:45 to 10:47 UTC with `curl` against the API Gateway
and the direct Cloud Run URL of `pf-ops-billing`, plus a read of the service logs.
No credential of a PF user was available, so that case is not covered. Hosts and project
identifiers are not recorded here.

## Criterion 2: rejected, no email

Route `/billing/reports/daily` (gateway) and `/reports/daily` (direct), every HTTP method.

| Method | Gateway, no token | Direct Cloud Run, no token | Gateway, Google identity token in `Authorization` |
| --- | --- | --- | --- |
| POST | 403 | 403 | 401 |
| GET, PUT, PATCH, DELETE, OPTIONS, HEAD | 405 | 403 | 405 |

- Every request was rejected. The gateway answers 405 for any method other than `POST`
  before authentication; the `POST` cases are rejected with 403 (no token) and 401 (Google
  token). Direct calls are rejected by Cloud Run itself (403, "request was not authenticated").
- Logs of the billing service from the start of the checks: 14 entries (the direct calls of
  two passes), all `403` from the platform. No application log entry (no `report_sent`) and no
  gateway-origin request reached the service, so no email was sent.

Not covered:

- A PF user token (none available). To run it, a valid user token is needed; expected result
  per the contract is a rejection by the proxy.
- A direct call with a Google identity token. It was not tried on purpose: the owner's own
  account may hold an implicit invoke permission through a project role, so the call could send
  a real report. The service policy itself has one `run.invoker` binding (the proxy runtime
  account), per `iam-inventory-2026-12-17.md`.

## Criterion 3: no amount, query result or recipient in logs

Read of the 32 log lines of the real run of 2026-12-18 at 04:30 UTC (`report_sent`,
`alerts=1`, `services=14`, `lag_hours=4`, two `request_id` fields). Searched for the
recipient (`@`, mail domain) and for the month, week and day totals of that email: 0 matches.
The email subject carries the severity marker, the date and the request ID, no amount (seen
in the received email). The response body of the route was not captured in this check; the
protected acceptance test `tests/acceptance/test_no_leaks.py` covers it.

## Criterion 11: how the 7-day cost will be measured

Start 2026-12-25 (owner), read-only, same method as `export-crosscheck-2026-12-18.md`.
Daily net cost per service for 2026-12-18 to 2026-12-24 (days in `America/Santiago`, net of
credits, `_PARTITIONTIME` filter) for Cloud Run, Artifact Registry, Secret Manager, Parameter
Manager and BigQuery, plus the bytes billed by the report query (one run per day, 10 MiB per
run on 2026-12-17). The export cannot attribute cost to one Cloud Run service by label here;
the figure is therefore an upper bound shared with the other services, and the report's own
share is estimated from request count and bytes billed. State that limit with the figure.

## Criterion 9: IAM read-back of the runtime service account (2026-12-18, read-only)

Read with `gcloud` and `bq` using the owner's credentials. The runtime account
(`pf-ops-billing`) holds exactly:

- Project level: `roles/bigquery.jobUser`; `roles/parametermanager.parameterViewer` with the
  condition titled `only-pf-ops-billing-config`. No other project role.
- Export dataset: `READER` access entry (the dataset-level data viewer role). Not granted on any
  other dataset (`billing_export` is the only dataset in the project).
- Secrets: `roles/secretmanager.secretAccessor` on `PF_OPS_BILLING_SMTP` only; no binding on
  any other secret.

No write role and no database role. Matches the Constraints of the brief.
