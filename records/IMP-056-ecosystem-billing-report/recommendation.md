# Recommendation: ecosystem billing report

Date: 2026-12-16

Status: product and technical gates returned APPROVED WITH CONDITIONS on 2026-12-16; the blocking-before-approval conditions are applied; awaiting the owner's approval

Level: L

Scope: Design of `pf-ops-billing`, a workload-only platform-operations backend behind the API Gateway and `pf-svc-gateway-proxy`, called daily by `gcp-scheduler-runner`. It reads the Cloud Billing export and emails the cloud-cost report with threshold alerts.

Related artifacts: `brief.md`; `plan.md`; `investigation.md` (the read-only evidence of 2026-12-16); `contract-amendment-draft.md` (the IMP-029 amendment drafted with this record, not applied); `records/IMP-029-scheduler-workload-authentication/contract.md`; `records/IMP-020-scheduled-cloud-run-lifecycle-audit/implementation-decision.md`; `records/IMP-043-gateway-config-drift-check/brief.md`; `records/IMP-046-global-reference-write-authorization/brief.md`

Product-review: APPROVED WITH CONDITIONS (2026-12-16; an input to the owner's approval, see section 14)

Tech-review: APPROVED WITH CONDITIONS (2026-12-16; an input to the owner's approval, see section 14)

Approved: 2026-12-16 by the owner (conversation)

Superseded-by: none

## 1. Executive recommendation

Build the owner's choice A as the brief fixes it (gateway backend, `pf-ops-billing`, at-least-once delivery, thresholds in Parameter Manager, only the highest crossed threshold per period and scope). The one design choice still open is how the service decides which days are complete. The export holds data from 2026-10-01 to 2026-11-05 and nothing from December (checked twice on 2026-12-16), so missing days already happen.

| Option | Rule | Verdict |
| --- | --- | --- |
| A. Fixed lag | Settled day = report date minus 2, no data check | Rejected: a missing day would show as 0 CLP, which breaks criterion 7 |
| B. Watermark only | Settled when the latest `export_time` is at least 24 h after the day ends | Rejected: the watermark covers the whole table, so a missing day in the middle still counts as settled and shows as 0 |
| **C. Lag + watermark + day present (recommended)** | Settled when the day is at least 2 days old, has at least one export row, and the watermark is at least 24 h after the day ends | Recommended: it never shows a missing day as zero, works during a backfill, and its two numbers (2 days, 24 h) are tuned with the delay measured after 7 days of December data |

Narrowed against the brief: the brief says the export "is not retroactive" and that a 7-day delay can be measured from 2026-12-16. The evidence shows a backfill of earlier months and no December rows yet. The delay measurement starts only when December data arrives (section 9, readiness gate).

Defaults proposed to the owner and adopted here: (2) a threshold is crossed at `>=`; the week is the ISO week (Monday to Sunday) in `America/Santiago`, week to date. (3) Caller verification is IAM alone (section 5). (4) Deploy through `deploy-reusable.yml` with a no-database mode and one extra secret. (7) A missing export day gets a label in the report and no separate alert.

## 2. Current-code evidence and call paths

- Proxy routing: `forward` (`modules/pf-svc-gateway-proxy/src/pf_svc_gateway_proxy/main.py:687-792`) checks the request ID, then the service (`:701-708`), then `/user/internal` (`:710-715`). It classifies the token (`:721`) and calls `_workload_context` or `_user_context` (`:722-730`).
- The backend set is hard-coded with only `user` optional (`main.py:96-106`). An empty optional URL is returned as `""`, which is not `None`, so `forward` would proceed with an empty backend (`:702-703`). A new optional backend must treat empty as unknown.
- `reference` is hard-coded as the only workload service in two places: the loader (`main.py:366`) and the decision (`:593`). The known scopes are a code constant (`:42`).
- A compiled route drops its `service` (`main.py:378-383`), and matching compares only method and path (`:600-605`). If a second service is added without fixing this, a `billing.*` grant would also match the same path under `/reference/`.
- A scope that is granted but not enabled invalidates the whole policy (`main.py:429-433`). Granting `billing.report` without enabling it would therefore deny `reference.sync` too.
- The policy literal and `ENABLED_SCOPES` are at `workload_policy.py:16-54`; `version` must equal 1 (`main.py:392`).
- Proxy deploy: the IAM loop names `pf-svc-reference pf-svc-income pf-svc-user` (`.github/workflows/deploy.yml:123-130`). Backend URLs are in `--set-env-vars` (`:101`), and the loop that clears unsafe variables (`:73-83`) accepts URL characters. Nothing depends on the `pf-svc-` prefix, so a backend named `pf-ops-billing` needs only literal additions.
- Gateway route map: every path is explicit, with `x-google-backend` pointing at the proxy and `APPEND_PATH_TO_ADDRESS` (`modules/pf-svc-common/gateway/openapi/pf-svc-gateway-proxy.json:27-31`). A `/billing/...` path needs no name handling.
- Shared deploy (`modules/pf-svc-common/.github/workflows/deploy-reusable.yml`):
  - `database_secret_name` defaults to income's database secret (`:93-97`). The pre-flight check always checks it (`:432-435`), the deploy always mounts it (`:553-554`), and a Cloud SQL instance is attached from an inherited secret (`:638-644`). Without an explicit no-database mode, `pf-ops-billing` would receive income's database URL.
  - The runtime service account defaults to `<repo_name>@<project>` (`:154`), which is valid for `pf-ops-billing`. The per-repository image checks (`:324-339`) are no-ops for other names.
  - On a brand-new service, `gcloud run services update --remove-secrets` (about `:632-636`) runs under `set -eo pipefail` (`:533`). The first deploy of a new service therefore probably fails (inferred, not run).
  - The smoke test calls `/health` with a deployer identity token (`:819-827`), so the billing deployer needs invoke permission.
- Runner: endpoints are written in its own `deploy.yml` (`../gcp-scheduler-runner/.github/workflows/deploy.yml:40`), and `/reference/sync` uses `timeout` 270 and `max_attempts` 1. Execution is parallel by default when the request body has no `parallel` field (`src/app.py:226`). The body Cloud Scheduler sends is unverified.
- IMP-020 says the project "uses VPC Service Controls" (`implementation-decision.md:4-11`). The project has no parent organization, so no perimeter can apply (inferred). Also, `deploy-reusable.yml` already calls the Cloud Run API from GitHub-hosted runners (`:649-651`), which contradicts the IMP-020 premise.

## 3. Placement

`pf-ops-billing` (FastAPI, same stack as the other backends; `Decimal` throughout):

- interface: `POST /reports/daily` and `GET /health`;
- application: the period and settled-day rules, threshold evaluation, report building;
- infrastructure: a BigQuery reader, a Parameter Manager reader, an SMTP sender with STARTTLS.

There is no database and no domain data, and the service writes nothing (G7). Proxy changes are routing and authorization data only.

## 4. Contract

Route, workload-only: gateway `POST /billing/reports/daily`; the proxy forwards it to the backend as `POST /reports/daily`. Scope `billing.report`.

Request:

- empty query string; body empty or exactly `{}`;
- the report date, periods and recipient are never request fields;
- caller credential: the runner's Google OIDC token for `WORKLOAD_AUDIENCE` (the gateway moves it to `X-Forwarded-Authorization`);
- `X-Request-ID` is optional and follows the root contract.

Response `200`, status and counts only, never an amount:

    {"status": "sent", "report_date": "2026-12-17", "services": 7, "alerts": 2,
     "critical_alerts": 1, "missing_days": 0, "provisional_days": 2, "export_stale": 0}

`X-Request-ID` is echoed on every response.

Email:

- Subject: `[PF] Cloud cost <report_date> <request_id>`, prefixed `[critical]` when any critical alert exists. No amount and no recipient.
- Body: HTML. Every service name is escaped with `html.escape`, and each service shows its export service ID so the owner can copy it into a threshold.

| Status | Code / body | Emitted by | Email sent |
| --- | --- | --- | --- |
| 400 | `request_id_malformed` | proxy or backend | no |
| 400 | `body_not_allowed` (backend defence) | backend | no |
| 401 | `Invalid workload authentication.` | proxy | no |
| 403 | `Operation not permitted.` (identical for every denial, including every non-workload request to `billing`) | proxy | no |
| 404 | `Unknown backend service.` (`BILLING_URL` unset) | proxy | no |
| 429 | `too_soon` (an earlier run armed the minimum interval less than that interval ago; 10 minutes by default; the interval is armed when the email send is attempted, even if the SMTP send fails, and by a successful run, never when the query starts and never by a failure before the send; counted in a log field, never retried by the runner; owner decision 2026-12-17) | backend | no |
| 500 | `config_invalid`, `currency_mismatch`, `export_schema_invalid` | backend | no |
| 503 | `config_unavailable`, `export_unavailable`, `smtp_unavailable` | backend | no (an SMTP failure after data was sent to the server may still deliver) |
| 502 / 504 | backend unavailable / gateway deadline | proxy / gateway | unknown, so a duplicate is possible |

Logs carry the request ID, reason codes, counts, bytes billed and the watermark lag in whole hours. Never an amount, query row, recipient, threshold value or token.

`GET /health` returns `{"status": "ok", "service": "pf-ops-billing", "uptime_seconds": n}`. It is reached directly only by the deploy smoke test and is not routed through the gateway.

## 5. Caller verification

Proposed: IAM alone. Holders of `run.invoker` on `pf-ops-billing`:

- the proxy runtime account, granted by the proxy deploy loop;
- the billing deployer, needed by the shared smoke test at `deploy-reusable.yml:819-827`.

Principals with project-level Cloud Run roles that include invoke permission can also invoke (inferred) and are inventoried as [OP]. The backend makes no decision on `X-PF-*` headers, because header presence never counts. Residual risk: a holder can call the route directly, bypassing the proxy policy. Per call: one email to the fixed recipient, one query capped at 1 GiB, and SMTP quota use. The 200 response carries counts and flags, never amounts; the 500/503 reason codes reveal configuration or export state. The service itself does not bound the rate, so a loop could flood the mailbox, get the SMTP account suspended and consume the BigQuery free tier. Owner: `IMP-036`. This does not meet architect guardrail G5, so the owner must waive G5 explicitly (section 12); the waiver was renewed on 2026-12-16 with the corrected text of contract section 6a.

Compensating controls (required, contract section 6a): `--max-instances=1` and `--concurrency=1` on `pf-ops-billing`, and a best-effort in-memory minimum interval between runs. The interval is set here: 10 minutes by default. A request inside it returns a counted `429`-class response (reason code `too_soon`) and sends no email. One instance makes the memory check meaningful; a cold start resets it (residual limit).

Owner decision, recorded 2026-12-17 (conversation): the interval is armed when the email send is attempted, not when the query starts and not only on success. A transient failure before the email (BigQuery, configuration, work budget) does not arm it, so the Cloud Scheduler retry (retryCount 1, seconds later) can run and the day's report is not lost. A send attempt, even a failed SMTP one (the mail may have been delivered), arms it to avoid duplicates; a successful run arms it. Residual limit: a genuinely failing SMTP blocks the retry for the interval (10 minutes by default); the runner summary shows it and the owner can re-trigger. This replaces the earlier rule that a failed run does not arm the interval.

Contract test change: the owner approved the deliberate change of the contract test `test_mail_failure_does_not_lose_the_report_state`, renamed `test_mail_failure_still_arms_the_minimum_interval` (owner approved in the conversation on 2026-12-17).

Before the enabling PR (both [OP]): record the `get-iam-policy` output of the service showing no `allUsers` or `allAuthenticatedUsers` binding, and inventory the principals that can invoke, grant themselves invoker (`setIamPolicy` holders) or mint tokens for or impersonate the billing deployer, including the Workload Identity Federation pool conditions.

## 6. Data and money rules

Day and period boundaries:

- Report date R = the current date in `America/Santiago` when the request runs. Yesterday Y = R - 1.
- Usage day = `DATE(usage_start_time, "America/Santiago")`. Rows are hourly and Santiago's offset is whole hours, so no row spans two days.
- Watermark W = `MAX(export_time)` in the scanned window.
- Day D is present when at least one row has usage day D. It is settled when D <= R - 2, D is present, and W >= end of D (Santiago) + 24 h.

What the report shows:

- Latest settled day: the latest settled day in [R - 8, R - 2]. If none exists, the label reads "no settled day in the last 7 days", and daily thresholds are not evaluated for it (counted, not shown as zero).
- Yesterday: shown as "provisional" when present, "missing (not yet exported)" when absent.
- Week to date: the ISO week containing Y, from Monday to Y. Month to date: the month containing Y, from day 1 to Y. On Mondays the full previous week is reported, and on the 1st the full previous month.
- Each period sums the days present, adds "N of M days missing" when any are missing, and always adds "may change until the invoice closes".
- Month-to-date basis is the usage day, not `invoice.month`. This keeps daily, weekly and monthly on one Santiago calendar. The console's default view uses US Pacific days, so figures can differ slightly; the report says so.
- Export stale: when W < now - 48 h, a banner shows the last export date (a date, not an amount). The service still responds 200.

Money:

- Net = cost + credits (credits are negative), all `cost_type` values included.
- Casting happens per row before summing: `CAST(cost AS NUMERIC)` plus `IFNULL((SELECT SUM(CAST(c.amount AS NUMERIC)) FROM UNNEST(credits) c), 0)`, a per-row correlated subquery. Never `JOIN UNNEST`: it repeats `cost` for a row with several credits and drops a row with none. Float errors are never summed. Rows are read as `Decimal` by iterating them, with no dataframe or float step. The source columns are `FLOAT` (verified in `investigation.md`); from the cast on, everything is `Decimal`, and that limit is documented.
- Every row's currency must be `CLP`; otherwise the service returns 500 `currency_mismatch` and sends no email.

Rounding and comparison:

- Each displayed figure is rounded once to whole pesos with `ROUND_HALF_UP`, from its exact sum.
- Thresholds compare the rounded figure with `>=`, so the email and the alert always agree.
- Per-service figures round independently, so their sum can differ from the total by a few pesos (footnote in the email).
- Boundary tests: 2500 crosses, 2499 does not, 2499.5 crosses, 2499.49 does not.

Threshold evaluation:

- The period instances are: daily on the latest settled day, daily on yesterday (labeled provisional), weekly to date, monthly to date.
- For each instance and scope, only the highest crossed threshold is reported, with its severity.
- A provisional figure only undercounts, so a crossing on it is real unless a credit arrives later.
- A service scope with no rows in the period is not crossed and is counted as unmatched.

Query shape:

- one query per run over the window [min(month start of Y, ISO Monday of Y, R - 8), R);
- a partition filter on `_PARTITIONTIME` (ingestion-time partitioning, verified in `investigation.md`) with a lower bound at window start minus a margin; backfilled rows can land in a later partition than their usage day, so the margin is set by a test against a backfill fixture and the readiness gate;
- `maximum_bytes_billed` = 1 GiB;
- grouped by usage day, service ID, service description and currency; only the needed columns are selected; exceeding the byte bound fails loudly as 503 `export_unavailable`.

## 7. Parameter Manager design

Resource: one global parameter named `pf-ops-billing-config` with format `JSON`. The project comes from Application Default Credentials and the name is a code constant, so no new environment variable is needed.

Payload, rejecting unknown keys at every level:

    {"schema_version": 1,
     "export_table": "<project>.<dataset>.<table>",
     "currency": "CLP",
     "thresholds": [
       {"period": "monthly", "scope": "total", "severity": "warning", "amount_clp": 2500},
       {"period": "daily", "scope": "service:<SERVICE_ID>", "severity": "critical", "amount_clp": 3000}]}

The export table lives here because its name carries the billing account ID, which must stay out of the public repository.

Validation (any failure gives `config_invalid`):

- `schema_version` is 1 and `currency` is `CLP`;
- `export_table` matches project `^[a-z][a-z0-9-]{4,28}[a-z0-9]$`, dataset and table `^[A-Za-z0-9_]{1,1024}$`; it is interpolated only inside backticks (identifiers cannot be bound as query parameters), and a dataset-only data-viewer grant limits a bad value to the export dataset;
- there is at least 1 threshold, with no upper cap (evaluation is linear, the email size depends on the number of period and scope instances, and the brief allows any number);
- `period` is one of daily, weekly, monthly;
- `scope` is `total` or `service:` followed by an export service ID (`XXXX-XXXX-XXXX`, hexadecimal);
- `severity` is warning or critical;
- `amount_clp` is a JSON integer from 1 to 10^12. Floats are rejected (`json.loads` with a raising `parse_float`), `NaN` and `Infinity` are rejected (a raising `parse_constant`), and booleans are rejected;
- no duplicate (period, scope, amount);
- within each (period, scope), every warning amount is below every critical amount, so a higher warning cannot hide a crossed critical;
- no `__REF__` secret references.

Versioning and read path:

- A threshold change is a new version named `vYYYYMMDD-NN`, with no code change and no deploy.
- On each request, the service lists the parameter's versions, takes the newest enabled one by `create_time` (ties broken by name; zero enabled versions, or more than one page of versions, gives `config_invalid`), and reads its payload (`GetParameterVersion`, full view; render is not needed because the payload holds no references). That is about 2 operations per run.
- Rollback = disable the bad version. If no version is enabled, the service returns `config_invalid`.
- The parameter is read on every request with no cache. An unreadable parameter returns 503 `config_unavailable`, an invalid one 500 `config_invalid`. No email is sent in either case, and only the reason code is logged.

IAM:

- `roles/parametermanager.parameterAccessor` plus list permission (`roles/parametermanager.parameterViewer`) on this parameter only.
- Role names and resource-level IAM are unverified ([OP]). If only project-level grants exist, list the project's parameters and record the wider grant as a risk.
- Whether a "latest" version alias exists is unverified; if it does, use it instead of listing.

Cost: free. The free tier is 6 versions and 10,000 accesses a month per billing account. This item uses about 3 versions and about 60 accesses a month; keep at most 6 versions by deleting old ones. Beyond the free tier the price is about 0.10 USD per version per month and 0.06 USD per 10,000 accesses (the source is ambiguous on when the version price applies).

Cheaper alternatives considered:

- a file in the repository: rejected, because the public repo would reveal spend levels;
- a Secret Manager secret: it works, but the thresholds are not secret, it adds a likely billable version beyond the 4 existing secrets, and every change needs a new instance to pick it up.

## 8. Platform-operations class, deploy, timeouts, rotation

- Class: a `pf-ops-*` section in the root `AGENTS.md` (text in `contract-amendment-draft.md`). The automation handles the name with literal additions only:
  - the proxy gets an optional `BILLING_URL` (a GCP environment variable, sanitized by the same loop) and an IAM loop entry that runs only when `BILLING_URL` is set;
  - the route map gets one path;
  - `modules/INDEX.json` needs no change to `update-workspace.py`, which has no prefix filter.
- Deploy: `deploy-reusable.yml` gets two new inputs.
  - `database_mode`: `required` (the default; unchanged for every consumer) or `none`. `none` skips the database secret pre-flight, the database secret mount and the Cloud SQL attachment, and ignores `database_secret_name`.
  - `extra_secret`: one `ENV=SECRET` pair matching `^[A-Z][A-Z0-9_]*=[A-Za-z0-9_-]+$`, checked in the pre-flight and mounted as `:latest`.
  - Also guard the legacy `--remove-secrets` update and the previous-revision lookup so they do not run on a service that does not exist yet. Otherwise the first deploy is manual.
  - Compatibility test: the existing callers get a byte-identical deploy command.
  - Step 5 design after review (2026-12-17): input `allow_first_deploy` (default `false`, opt-in) tolerates only the anchored `Cannot find service` error on the legacy update and the previous-revision describe; any other error still fails. Standard output and standard error are kept separate. `database_mode=none` emits `--clear-secrets` (only when no secret is mounted) and `--clear-cloudsql-instances`. `max_instances` and `concurrency` are validated as positive integers.
  - Service additions recorded (pending since the plan): error codes `query_not_allowed`, `work_budget_exceeded` and `internal_error`, and the response counters `services`, `missing_days` and `provisional_days` (section 4 shows them in the 200 body).
- SMTP configuration: one Secret Manager secret, `PF_OPS_BILLING_SMTP` (JSON with host, port, username, password, from, to). The owner creates it from the `MAIL_*` values in an [OP] step; CI never writes it. It is exposed as a secret environment variable, never in `--set-env-vars`. The recipient stays out of git and out of requests. The connection uses STARTTLS with `ssl.create_default_context()`, because the library default is an unverified context; a test asserts it.
- Timeouts:
  - service work budget 60 s (BigQuery 30 s, Parameter Manager 10 s, SMTP 20 s);
  - runner `timeout` 120 s, `max_attempts` 1;
  - gateway deadline 150 s;
  - Cloud Run and proxy 300 s.
  - This holds if the runner runs its endpoints in parallel (inferred from `app.py:226`). Run sequentially, the worst case is 270 + 120 s, above the 300 s Scheduler deadline (typical: about 72 + 40 s).
- Rotation: owned by the owner. One procedure goes in `pf-ops-billing/docs/operations.md`:
  1. rotate the password at the provider;
  2. update the GitHub organization `MAIL_*` secrets;
  3. redeploy the runner;
  4. add a new version of `PF_OPS_BILLING_SMTP`; the next cold start picks it up (inferred; a redeploy forces it);
  5. disable the old version after one successful report.

  No separate item.

## 9. Rollout and rollback (one implementation run per step; the numbers match `plan.md`)

| # | Repository | Step | Rollback |
| --- | --- | --- | --- |
| 1 | [OP] | Enable a free GCP Budget (CLP, monthly, several % thresholds) now, and keep it after release as an independent backstop | Delete the budget |
| 1b | [OP] | Readiness gate: December data present and continuous for 7 days; record the watermark lag. Protect the runner `main` branch | n/a |
| 2 | pf-improvements, pf-base | IMP-029 amendment 1 and root `AGENTS.md` text, technical security review | Revert |
| 3 | owning repos (`pf-tester`) | Contract and acceptance tests (proxy negative matrix; report, threshold and money rules) | Revert |
| 4 | pf-ops-billing + [OP] | Repository, service account, IAM grants, secret, parameter, service; manual first deploy if step 4 is not merged | Delete the service; nothing calls it |
| 5 | pf-svc-common (after IMP-043) | `database_mode`, `extra_secret`, first-deploy guards | Revert; defaults are unchanged |
| 6 | pf-svc-gateway-proxy | Closed set, user-access table, service-aware matching, optional `BILLING_URL`, scope in catalog but disabled, conditional IAM loop entry. Every `/billing` request still gets 403 | Revert the PR, or shift traffic to the previous named revision, then `--to-latest`. The IAM grant is additive: remove it by hand if needed |
| 7 | pf-svc-common [OP] (IMP-043 procedure) | Route `POST /billing/reports/daily`, deadline 150 s, no `security` | Previous gateway config |
| 8 | pf-svc-gateway-proxy | Enabling PR: `billing.report` added to `ENABLED_SCOPES` and granted to `scheduler-runner` in the same PR | Revert: back to 403 |
| 9 | gcp-scheduler-runner | Endpoint (`google_oidc`, timeout 120, `max_attempts` 1) | Remove the endpoint |
| 10 | pf-postman, pf-base | Negative cases (no token, user token, Google token only in `Authorization`, `OPTIONS`/`HEAD`: 403); repository map, `modules/INDEX.json` | Revert |
| 11 | all | Reviews, controlled run, 7-day cost measurement | n/a |

## 10. Tests (negative cases first)

- Proxy:
  - every method to `/billing/*` with no token, a user token, a Google token only in `Authorization`, or a malformed token gives 403 with the identical body and no introspection call;
  - a workload granted `billing.report` cannot reach `POST /reference/reports/daily`;
  - granting a scope that is not enabled denies all workloads (the existing behaviour, documented);
  - `/income/*` and `/user/*` stay denied;
  - `reference.sync` is unchanged;
  - an empty `BILLING_URL` gives 404 and leaves the other services working;
  - the user-access table names every backend;
  - `.`, `..`, `%2e` and `//` forms on `/user/internal` are denied (proxy step 3 test).
- Service:
  - a second run inside the minimum interval (10 minutes by default) returns the counted `429`-class response and sends no email; after the interval it runs;
  - deploy settings: `--max-instances=1` and `--concurrency=1`;
  - currency mismatch;
  - a missing day is never zero;
  - backfill: W is high while a day has no rows;
  - ISO week across a month boundary; DST change days in Santiago;
  - the four boundary values in section 6;
  - highest-only selection;
  - warning/critical inversion rejected;
  - float amounts rejected;
  - HTML escaping;
  - STARTTLS required;
  - no amount in the response, logs or errors.

## 11. Cost statement

Infrastructure:

- Cloud Run: one request a day, about 30 to 60 s, within the free tier.
- BigQuery: one query a day of 10 MB minimum billed, about 0.3 GB a month, within the 1 TiB free tier. Storage is within 10 GB.
- Parameter Manager: free.
- Secret Manager: one new secret with 1 to 2 versions, possibly beyond the 6 free versions because 4 secrets exist, at about 0.06 USD a version a month.
- Artifact Registry: one image of about 150 MB, possibly beyond 0.5 GB free, at about 0.015 USD a month.
- Cloud Scheduler: no new job (4 already exist, above the 3 free).

Estimate: under 0.20 USD a month (inferred; measured after 7 days, criterion 11). Engineering cost: about seven repositories and one more proxy service to maintain (an accepted architect finding).

Cheaper alternatives considered:

- A free GCP Budget: zero code, but monthly only, percentages of a single budget, no daily or weekly period and no daily report. Kept as the backstop.
- The owner-rejected Cloud Run Job with its own Scheduler: about 0.10 USD a month for the extra job plus a second deploy path. Not reopened.
- Billing anomaly detection: free, but no CLP threshold ladder.

## 12. Final decision and approvals still needed

Recommend option C with the rules above. The owner still decides:

1. Waive architect guardrail G5 (IAM alone, the billing deployer as a second invoker).
2. Accept the timeout values (60 / 120 / 150 / 300 s).
3. Daily thresholds also on the provisional yesterday (recommended), or on the settled day only.
4. The readiness gate (December data present and continuous for 7 days) before step 9 (the runner endpoint).
5. Confirm the Cloud Scheduler retry count for the runner is 1 (unconfirmed live).

Owner answers (2026-12-16, conversation): yes to all five. Item 5 was also checked read-only on the same day: the runner's Scheduler job has `retryCount` 1, an `attemptDeadline` of 300 s and a daily schedule at 04:30 UTC, so a failure can send at most one duplicate email (two in total), as the brief accepts. The owner's answers are inputs to the gate, not its approval.

For the product review: month to date on the usage day and not the invoice month; net cost with no gross and credit split; a stale export only labeled. For the technical review: policy schema `version` 2; the user-access table validated apart from the grants; the `deploy-reusable.yml` input design and its first-deploy guards.

## 13. Risks

- The export may stay empty or be backfilled partially. During a backfill, a partly loaded day can look settled; hence the readiness gate in step 1b.
- A genuinely failing SMTP arms the interval, so the Scheduler retry gets `429` and the report is not sent until the interval (10 minutes by default) passes; the runner summary shows it and the owner can re-trigger (owner decision 2026-12-17, section 5).
- The runner's Scheduler retry count is 1 (verified 2026-12-16), so a failure sends at most 2 emails. A change to that count would break the accepted bound.
- If the runner runs its endpoints sequentially, the time budget can exceed 300 s in the worst case.
- Unverified: Parameter Manager role names, resource-level IAM and a "latest" alias; the partition column of the export table; consumers of `deploy-reusable.yml` other than the three services.
- Secret Manager and Artifact Registry costs may be slightly above free (cents).
- Days in Santiago and in the console's Pacific days differ, so a figure-by-figure comparison with the console will not match.

## 14. Gate results and conditions (2026-12-16)

Both verdicts are inputs to the owner's approval, not the approval.

Technical decisions:

- The 200-threshold cap is dropped (section 7). The policy `version` 2 needs no coordinated deploy order: `workload_policy.py` and `main.py` ship in one image and nothing else reads the policy. The 1 GiB query bound is accepted. The Parameter Manager read is list, then get; a "latest" alias replaces it only if one is documented and verified. `export_table` in the parameter is acceptable with the validation of section 7.
- Only the route-map step (plan step 7) strictly needs `IMP-043` released. The shared-deploy step (plan step 5) may go earlier if no `IMP-043` branch is open in `pf-svc-common`, because every consumer pins that workflow by commit. The proxy and enabling steps do not depend on `IMP-043`.

Conditions by stage:

| Before | Condition |
| --- | --- |
| Approving the brief and plan | One step numbering (done); the dated brief Amendment 2 with the criteria changes (done); the cap dropped and the decisions recorded (done) |
| Any code | The contract amendment draft revised for the security review points (done in the draft) and approved by the owner; the money and SQL rules of section 6 (done); STARTTLS with a default context and a test (done); the export partition column confirmed with a sanitized `bq show`; the free GCP Budget enabled and its date recorded in the plan log; `pf-tester` tests written and failing for the right reason |
| Route-map step (7) | `IMP-043` released and its procedure used; the proxy step deployed, with every `/billing` call returning 403 at the deployed proxy |
| Enabling PR (8) | The billing service deployed; the invoker inventory recorded; no public binding |
| Runner step (9) | Runner `main` branch protection in place, or the owner accepts the risk in writing; the readiness gate passed or a dated owner exception; a controlled run as the runner returns 200 and its email matches the known-day dataset |
| Follow-up | An owner for the dated correction of the `IMP-020` VPC Service Controls statement |

Product conditions added to the design: the email subject carries a stale marker when the export is older than 48 hours (a date, not an amount), with no separate alert; a daily alert computed on the provisional yesterday is labeled "provisional".

Decision date: if December data is still missing on 2026-12-23, the owner decides between investigating the export and shipping with the "no settled day" label.

Reviewers at implementation: `pf-security-reviewer` on every step; `pf-domain-reviewer` on the service steps (its registry does not exist yet, so it reports every rule as unverified; these display and rounding rules are owner decisions, not regulation).

Owner decisions still open: the order of `IMP-043` and `IMP-056` in the Project (both reviewers propose `IMP-043` first; the owner records the rank); accepting the runner-branch risk if it stays unprotected; approving the amendment and the gate.

Owner decisions of 2026-12-16 (conversation):

- Approved the brief with its amendments, the plan, this recommendation and the amendment draft. Code still waits for the "before any code" conditions above.
- `IMP-043` takes Queue rank 1 and this item moves behind it; the owner updates the Project, which is the source of truth for the rank.
- If December data is still missing on 2026-12-23, ship with the "no settled day" label, and investigate the missing data in parallel (first findings in `investigation.md`).
- The runner `main` branch is to be protected; the owner confirms when it is done.
