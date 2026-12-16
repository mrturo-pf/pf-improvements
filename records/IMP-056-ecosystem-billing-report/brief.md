# Brief: ecosystem billing report

Date: 2026-12-16

Status: approved by the owner on 2026-12-16 (conversation); intake review completed 2026-12-16 (product: approve with conditions; technical: approved with conditions; architect: coherent with concerns); the recommendation is next; the owner asked for Queue rank 1 (to be set in the Project)

Level: L

Scope: A new platform-operations backend, `pf-ops-billing`, reached only through the API Gateway and `pf-svc-gateway-proxy`, is triggered once a day by `gcp-scheduler-runner`, reads the Cloud Billing export in BigQuery, and sends one HTML email with the cloud cost of the ecosystem and the alerts for the owner's CLP thresholds.

Related artifacts: `plan.md`; `records/IMP-029-scheduler-workload-authentication/contract.md` (the workload principals and scopes this item amends); `records/IMP-020-scheduled-cloud-run-lifecycle-audit/implementation-decision.md` (the precedent for platform workers as Cloud Run Jobs); `records/IMP-043-gateway-config-drift-check/brief.md` (gateway route-map procedure this item waits for); `records/IMP-046-global-reference-write-authorization/brief.md` (same proxy authorization files, never in parallel); `portfolio-roadmap.md`

Approved: 2026-12-16 by the owner (conversation)

Superseded-by: none

Type: cost

## History

- 2026-12-16: a manual review of the Cloud Billing report for 2026-12-01 to 2026-12-15 found that one Cloud Run Job, run every minute by Cloud Scheduler (the `pf-svc-user` identity outbox), was about 85% of the net spend (13,213 of 15,497 CLP). The cost was flat at about 1,600 CLP per day from 2026-12-08 and nothing alerted. The owner changed that Scheduler to hourly the same day (recorded in `records/IMP-021-multi-user-workspaces/evidence/production-cutover-2026-12-05.md`).
- 2026-12-16: the owner enabled the standard usage cost export to BigQuery (a dataset in the production project, location `US`). It is not retroactive: data exists from that date only.
- 2026-12-16: intake review (product, then technical, then architect). Product and technical approved with conditions and confirmed Level L. The architect recommended a different shape (a Cloud Run Job with its own Scheduler, outside the request path, ADR-A) and objected to the `pf-svc-*` name. The owner decided to keep the backend through the gateway (A) and chose the name `pf-ops-billing`; the architect's guardrails G1 to G7 become conditions of that choice (see Intake conditions).
- 2026-12-16: after reading the draft, the owner renamed the service to `pf-ops-billing`, changed the alert rule to report only the highest crossed threshold per period and scope, and approved the brief in the conversation. The brief is frozen from this point; later changes are dated amendments.

## Objective

The owner receives, every day, an email with the ecosystem's cloud cost and the alerts for the thresholds the owner configured, so a cost leak is seen within a day and not by hand in the console. The report is produced by a new service that scales to zero, with no database, and costs about 0 CLP a month (inferred; measured after 7 days).

The report shows:

- the total cost of yesterday (provisional), of the latest settled day, and of the month to date;
- the cost per service for the same periods;
- an alert section listing, for each period and scope, only the highest crossed threshold with its severity (`warning` or `critical`).

## Owner decisions (2026-12-16, conversation)

1. Shape: a backend behind the API Gateway and `pf-svc-gateway-proxy`, triggered by `gcp-scheduler-runner` in its existing daily run; no second Scheduler job. The architect's alternative (a Cloud Run Job with its own Scheduler) was presented and not chosen.
2. Name: `pf-ops-billing` (first chosen as `pf-ops-ecosystem-billing`, shortened by the owner on 2026-12-16). Here "billing" is the cloud billing of the platform that runs the PF ecosystem, not the owner's personal finances; the `pf-ops-` prefix (platform operations) marks that. The record slug `ecosystem-billing-report` is unchanged, because the ID and slug are stable identifiers.
3. Delivery: at least once. A failed or retried run may send a second email; the report date and the request ID in the subject make a duplicate obvious. At most one duplicate is accepted.
4. Thresholds live in GCP Parameter Manager, not in the repository (the repository is public and thresholds reveal spend levels).
5. When several thresholds of the same period and scope are crossed, the report lists only the highest one (the largest amount) with its severity; lower crossed thresholds are neither listed nor counted. The owner reversed an earlier draft that listed all of them, after the product review recommended this.
6. Priority: Queue rank 1, and implementation starts as soon as the task is defined (the dependencies in the plan still apply).

Thresholds (owner requirement): in CLP; periods `daily`, `weekly`, `monthly`; scope `total` or one service; any number of thresholds for the same period and scope; each classified `warning` or `critical`; more can be added later without a code change. Example the owner gave: monthly, total, warning at 2,500, 5,000 and 7,500; critical at 10,000, 15,000, 20,000, 25,000, 30,000, 35,000, 40,000, 45,000, 50,000, 60,000, 70,000, 80,000, 90,000 and 100,000.

## Non-objectives

- No dashboard, no per-SKU alert, no cost-optimization advice, no automatic remediation (the service never pauses, changes or deletes anything).
- No cost history in a database and no database at all.
- No user-facing route: a user token must never be able to trigger the email.
- No retroactive data before 2026-12-16.
- No second Scheduler job.
- No export of Cloud Logging to BigQuery.
- No amount in the HTTP response, in logs or in an error.
- No currency conversion (the service asserts CLP; a conversion would depend on the exchange rates owned by `pf-svc-reference`).
- No access to PF domain data or tables (platform-operations services never read or write them).
- This is runtime reporting, not cost governance: `IMP-020` (resource lifecycle) and `IMP-022` (infrastructure) keep that scope and are not duplicated.

## Affected repositories

- New: `pf-ops-billing` (the service and its `docs/api.md`).
- `pf-svc-gateway-proxy` (workload policy, optional backend URL, workload-only rule).
- `pf-svc-common` (gateway route map and OpenAPI; shared deploy workflow gets a no-database mode and an extra-secret input).
- `gcp-scheduler-runner` (external dependency: its endpoint list is written in its own `deploy.yml`, so this is a code change in that repository, not only configuration).
- `pf-postman`, `pf-base` (root `AGENTS.md` repository map, ownership and documentation-contract lists, a new platform-operations class, `modules/INDEX.json`), and `pf-improvements` (the IMP-029 contract amendment and these records).

## Constraints

- API Gateway is the only approved entry point; no direct Cloud Run URL as a consumer endpoint. The backend-to-proxy identity rule and the `X-PF-Principal-*` trust rule of the root `AGENTS.md` apply. The root rules are written for `pf-svc-*` backends; this item applies them to `pf-ops-billing` explicitly, and the new repository class is documented in the root `AGENTS.md` (ADR-C).
- The `X-Request-ID` contract applies (valid UUIDv4 preserved or generated, echoed, bound to logs, propagated).
- The IMP-029 contract allows workloads only on `reference` routes and says no route is workload-only. This item amends it (see Acceptance criteria 2 and 10); `/income/*` and `/user/*` stay permanently denied.
- The Cloud Run service has its own least-privilege identity: BigQuery data viewer on the export dataset only, BigQuery job user on the project, Secret Manager accessor on the SMTP secret only, read access to its Parameter Manager parameter only; no database, no write role, no `run.invoker` on anything.
- Every query uses `maximum_bytes_billed` and a date or partition filter. Cost and credit columns are probably `FLOAT64` (unverified): cast to `NUMERIC` in SQL and use `Decimal` from there on. CLP is shown as whole pesos.
- The SMTP values come from the organization-level GitHub secrets (`MAIL_*`); the password is stored in Secret Manager at runtime, never as a plain environment variable and never in git. The recipient is configuration, never a request field.
- The runner runs all its endpoints in one request and returns 500 when one fails; Cloud Scheduler then retries the whole job once. A billing failure therefore re-runs the other endpoints, and a failure elsewhere can send a second report. The owner accepts this (decision 3 and decision 1); the response is status and counts only because the runner records responses in its summary email.
- The runner fires at 04:30 UTC: 01:30 in Chile in summer, 00:30 in winter. At that hour the previous day is still being exported and is badly undercounted; the report labels it provisional.

## Acceptance criteria

1. After a scheduled run through the gateway, the owner receives one email with the yesterday (provisional), settled-day and month-to-date totals, the cost per service, and the alert section. Verified with a controlled run against a known-day dataset.
2. A user token, no token, a Google token sent only in `Authorization`, and a direct Cloud Run call are rejected and send no email, for every HTTP method including `OPTIONS` and `HEAD`. The route is workload-only by policy data, not by a service-name branch.
3. The route's response carries only status and counts, no amount. Logs, errors and the email subject carry no amount, query result or recipient.
4. Thresholds are read from Parameter Manager. For every period and scope, only the highest crossed threshold is reported, with its severity; lower crossed thresholds are not listed or counted. Adding or changing a threshold is a new parameter version, with no code change. Boundary tests cover a value exactly at a threshold and one peso below it, following the comparison rule chosen in the recommendation. An invalid or unreadable parameter fails closed with a non-2xx response and no amount in the log.
5. Money uses `NUMERIC` and `Decimal` end to end after the cast, whole pesos on display, and the service fails loudly when the export currency is not CLP.
6. A failed run is visible without searching the console (a non-2xx response, the runner's own summary). A retry may send at most one duplicate, identifiable by the report date and request ID in the subject.
7. A provisional or missing day is labeled in the report and is never shown as zero cost.
8. No secret, credential, recipient or threshold value is in git. The SMTP password lives only in Secret Manager.
9. The service identity has no write role and no database access; the roles are exactly those in Constraints.
10. The IMP-029 contract, `docs/api.md`, the gateway OpenAPI, Postman, the root `AGENTS.md` and `modules/INDEX.json` are updated in the same change. The existing `reference` workload path does not regress, and `/income/*` and `/user/*` stay denied (tests).
11. Cost is stated at deployment and measured after 7 days of operation; the figure is recorded at acceptance.
12. HTML escapes every service name from the export, SMTP uses STARTTLS and fails closed.

## Questions for the recommendation

1. Settled day: the rule (for example `today minus 2` or an `export_time` watermark), the day boundary time zone (`America/Santiago`), and the month-to-date basis (usage date or invoice month). The wording is "may change until the invoice closes", never "closed". Needs the export schema and a delay measured over at least 7 days (the export starts 2026-12-16).
2. Comparison and rounding: crossed means at or above the threshold (proposed) or strictly above; the rounding mode; the weekly period (proposed: ISO week, Monday to Sunday, `America/Santiago`, week to date).
3. Backend caller verification: check the `email` claim of the Cloud Run-verified token (depends on `IMP-029` operator item 14, unverified) or rely on IAM alone with only the proxy holding `run.invoker` (a residual risk owned by `IMP-036`).
4. Deploy path: extend `deploy-reusable.yml` with a no-database mode and an extra-secret input (recommended by the technical review and the architect) or a dedicated workflow (drift debt, the pattern `IMP-048` is correcting).
5. Parameter Manager: API availability and enablement, location, price, format (JSON proposed), IAM role, versioning, and the failure behavior; whether it stays within a near-zero cost. Cheaper alternatives to state: a file in the repository (rejected: public repo reveals spend levels) and a Secret Manager secret.
6. The new naming class: a platform-operations class in the root `AGENTS.md` and whether the gateway automation (proxy IAM loop, route map, environment variables) handles a backend whose name is not `pf-svc-*`.
7. A missing export day: an alert or only a label in the report (open since the product review).
8. Timeouts: the runner timeout must be below the gateway deadline, which must be below 300 seconds; the cold start chains gateway, proxy and billing (about 30 seconds, inferred).
9. Whether the single rotation procedure for the three copies of the SMTP credentials (GitHub secrets, the runner, Secret Manager) is documented here or in another item.

## Intake conditions

From the product review:

- The brief states the comparison with GCP Budgets and anomaly detection (free, email-only, no daily or weekly period, no multi-threshold ladder in CLP, no daily report) and the distinction from `IMP-020` and `IMP-022`. A free Budget alert is an interim hedge the owner can enable now at no code cost.
- The email goes only to the owner address configured as a secret.
- Cost is measured after 7 days (criterion 11).
- The IMP-029 change is reviewed by the technical role as a security contract change before any code.

From the technical review (blocking):

- Before the recommendation gate: the settled-day, time zone, month-to-date, rounding and comparison rules (question 1 and 2); the deploy path (question 4).
- Before any code: the IMP-029 contract amendment, covering the allowed set `{reference, billing}`, `/income` and `/user` still denied, the workload-only denial of the user path for every method, and the backend caller verification (question 3).
- Before the gateway route-map step: `IMP-043` released and its procedure used.
- Before the runner step: the runner `main` branch protection confirmed, or the owner accepts the risk in writing.

From the architect (conditions of the owner's choice of A):

- G1: the workload-routable services are a closed, reviewed set (`reference` and this service); changing it needs an ADR and a contract amendment.
- G2: the policy loader still rejects `income` and `user`.
- G3: user-path denial is policy data (per service), checked before introspection with the identical 403 body.
- G4: new scopes are namespaced per service and enter the catalog disabled.
- G5: the backend checks the caller is the proxy runtime identity and that the principal type is `workload`.
- G6: the new backend URL is optional in the proxy, like `user`, so a missing value cannot take down `/reference` and `/income`.
- G7: platform-operations services never read or write PF domain data.
- The architect's structural findings are recorded as accepted risks of choice A: the runner coupling (a failure re-runs unrelated endpoints), the widening of the workload model before `IMP-046` is designed (so `IMP-046` is designed against the amended model, never in parallel), and about seven repositories for one daily report.

## Risks

- The provisional numbers change after the day closes; the report says which figures are provisional.
- The first reports have little history; the thresholds work from day one, so the alert section is useful immediately.
- Cloud Scheduler retries and the runner's single request can duplicate the email (accepted).
- Parameter Manager is a new dependency of the platform (price and behavior unverified).
- The runner repository deploys with its own workflow and its branch protection is reported as missing (unverified).

## Amendment 1 (2026-12-16): evidence that corrects statements above

The brief is frozen; these corrections are recorded here and in `investigation.md`, not by rewriting the text above.

- The export is not limited to data from 2026-12-16 (History, Non-objectives, question 1). On 2026-12-16 it holds usage from 2026-10-01 to 2026-11-05 and no December rows. Why is unknown. The 7-day delay measurement therefore waits for current data.
- The cost and credit columns are verified as `FLOAT` and the currency as `CLP` (Constraints).
- The IAM sentence "read access to its Parameter Manager parameter only" depends on resource-level grants that are not yet verified (Constraints).
- The shared deploy smoke test needs the billing deployer to hold `run.invoker`, so "no `run.invoker` on anything" and "only the proxy" are replaced by: the proxy runtime identity and the billing deployer (`recommendation.md`, section 5).
- The project has no parent organization, so the VPC Service Controls check of the plan's step 1 is not applicable (inferred); the `IMP-020` statement that the project uses it needs a dated correction.
- Parameter Manager costs nothing at the planned use (free tier of 6 versions and 10,000 accesses a month).

## Amendment 2 (2026-12-16): criteria text required by the product and technical gates

The brief is frozen; the acceptance criteria above are read with these changes.

- Criterion 1: the controlled run uses a known-day dataset covering yesterday, the latest settled day, month to date, per-service totals, and a day with no rows.
- Criterion 3: the subject carries the report date, the request ID, and `[critical]` or a stale marker; it carries no amount and no recipient.
- Criterion 4: a threshold is crossed at or above its amount (`>=`), on the whole-peso figure.
- Criterion 7: the stale-export banner shows the last export date; a daily alert computed on the provisional yesterday is labeled "provisional".
- Criterion 11: the 7-day cost measurement starts at the first real report, and the figure is recorded in the plan change log.
- New criterion 13: the runner endpoint is added only after 7 continuous December days are present in the export, or with a dated owner exception.
