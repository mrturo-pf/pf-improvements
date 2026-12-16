# IMP-021 production cutover evidence

Date: 2026-12-05  
Evidence type: sanitized operational validation  
Scope: outbox processing, canonical owner verification, income ownership cutover, and gateway authentication.

## Sanitization

This artifact contains no credentials, tokens, email addresses, identity UIDs, database URLs,
financial values, raw production payloads, or personal data. Identity correlation was performed
locally with truncated one-way hashes and is not reproduced here.

## Identity and ownership inventory

The read-only Neon inventory reported:

- one local PF user;
- one active local user;
- zero disabled local users;
- one active registration-allowlist entry;
- ten expected `INC_` tables with `USER_ID`;
- zero rows with `USER_ID IS NULL` in every expected income table;
- one distinct non-null owner in every expected income table;
- no expected income tables missing;
- no unexpected income tables;
- ten user-ownership foreign keys.

No income backfill was executed because the ownership invariant was already satisfied.

The locally refreshed Google identity token matched the only local user's canonical identity by
truncated hash, had `email_verified=true`, and was used only through the approved gateway contract.

## Outbox deployment

The identity-action outbox was deployed as:

```text
Cloud Run Job: pf-svc-user-identity-outbox
Cloud Scheduler: pf-svc-user-identity-outbox-minute
Cadence: once per minute
Region: us-central1
```

The cadence above is the original deployment. It was later changed to once per hour; see
[Follow-up: outbox cadence (2026-12-16)](#follow-up-outbox-cadence-2026-12-16).

The Job uses a dedicated runtime service account, the Neon Secret Manager reference, and a
project-scoped custom IAM role containing only `firebaseauth.users.update`. Scheduler has
`roles/run.invoker` on the Job only.

Manual Job executions completed successfully and emitted the sanitized completion event:

```text
Identity outbox batch completed
```

Scheduler-triggered requests returned HTTP 200.

## Authentication cutover

`pf-svc-income` was deployed with:

```text
AUTH_MODE=USER_ONLY
```

The gateway was configured with the Identity Platform audience, the private `pf-svc-user` backend
URL, and the bounded user-context cache.

Gateway smoke results:

```text
authenticated income request: HTTP 200
anonymous income request: HTTP 401
```

The legacy owner's JIT provisioning through the public user contract completed successfully and
returned zero visible workspaces, which is valid for the initial user state.

## Automated validation

```text
pf-svc-user: 6 passed, 4 skipped
pf-svc-gateway-proxy: 5 passed
pf-svc-income user-context/ownership tests: 3 passed, 1 skipped
pf-svc-income full local run: 594 passed, 1 skipped, 4 infrastructure errors
```

The four income errors require a local Docker/PostgreSQL daemon and are not treated as application
failures. The skipped integration coverage remains an evidence gap.

## Cross-user validation and remediation

The first deployed cross-user request exposed a real authorization defect: the secondary identity
received 25 payroll response entries with real period IDs belonging to the legacy owner. The response
was not accepted as evidence of isolation.

The defect had two parts:

1. the payroll window queries did not apply the current-user predicate to the current and historical
   period selections; and
2. the FastAPI repository dependencies did not explicitly bind the trusted `X-PF-User-ID` header,
   so the repository could receive a null ownership context.

The income service was rebuilt and traffic was explicitly promoted to the fixed revision after the
initial image deployments had remained at 0% traffic. The final sanitized results for the secondary
identity were:

```text
secondary_authenticated_status=200
secondary_authenticated_items=25
secondary_authenticated_period_ids=[]
secondary_period_539_status=404
anonymous_status=401
```

The 25 response entries are synthetic projections without real period IDs. The known owner period
`539` is not visible to the secondary identity, and anonymous access remains rejected.

The fixed source changes are:

- apply ownership predicates to current, previous, predecessor, and period-range selections;
- bind `X-PF-User-ID` explicitly with FastAPI `Header` dependencies;
- add a unit regression for the current-period ownership predicate.

## Workspace and membership validation

A temporary production workspace validation completed with the owner and the explicitly allowlisted
secondary identity. The workspace was archived after validation.

```text
create_workspace_status=201
create_invitation_status=201
accept_invitation_status=200
secondary_workspace_list_status=200
secondary_workspace_visible=True
owner_members_status=200
member_count=2
archive_workspace_status=200
```

The secondary identity became an active workspace member, while income authorization remained
user-scoped and did not expose the owner's real payroll periods.

## Concurrency validation

Three workspace creations were submitted concurrently as the same owner. All requests succeeded,
produced unique workspace IDs, and were archived during cleanup.

```text
create_statuses=201,201,201
unique_ids=True
archive_statuses=200,200,200
```

This validates the deployed workspace creation/archival path for this bounded case. It does not
replace the deeper concurrent administrator-transfer and outbox-claim tests.

## Template ownership deployment

The merged income ownership fix was rebuilt from `main` commit `7bdc3ca` and deployed to Cloud Run.
The active revision is `pf-svc-income-00066-dfs` with 100% traffic. The fix scopes PDF template
creation, reads, updates, and deactivation to the trusted `USER_ID` context.

After refreshing both Identity Platform tokens, the remote smoke completed successfully. A single
owner template request returned a transient gateway `504`, but three immediate retries returned
`200` with the owner payload. The secondary identity returned `200` with zero templates.

```text
owner_templates_retry_statuses=200,200,200
secondary_templates_status=200
secondary_templates_items=0
owner_payroll_status=200
owner_payroll_real_ids=539,540,541,542,543,544,545,546,547,548
secondary_payroll_status=200
secondary_payroll_real_ids=none
secondary_owner_period_status=404
anonymous_payroll_status=401
```

The transient owner `504` is recorded as an operational cold-start/first-request observation,
not an authorization failure. The deployed code and local PostgreSQL ownership integration
coverage are green.

## Outbox claim concurrency validation

With the local PostgreSQL container running, two outbox workers were executed concurrently against
one pending identity action. The integration test passed and confirmed that `FOR UPDATE SKIP LOCKED`
allows exactly one worker to claim/process the action.

```text
pf-svc-user integration tests: 11 passed
workers_claimed: [0, 1]
identity_action_executions: 1
final_status: COMPLETED
```

The test change is merged in `pf-svc-user` PR #10.

## Self-deactivation persistence validation

`pf-svc-user` PR #11 is also merged and adds PostgreSQL integration coverage for self-deactivation
without workspaces. The test verifies that the local user becomes `DISABLED` and that durable
`DISABLE_IDENTITY` and `REVOKE_REFRESH_TOKENS` outbox actions are created and cleaned up safely.
The HTTP/auth-time/admin-transfer scenarios remain separate gates.

## Follow-up: outbox cadence (2026-12-16)

The per-minute cadence deployed above was reduced to once per hour after the owner reviewed the
Cloud Billing report for 2026-12-01 to 2026-12-15.

- **Finding:** Cloud Run was 85% of the net spend (13,213 of 15,497 CLP). Its cost was flat at
  roughly 1,600 CLP per day from 2026-12-08. No service sets `min-instances`; the flat cost
  matched the outbox Job, which ran 1,440 times a day for 25 to 90 seconds each (1 vCPU,
  512 MiB), so it ran almost continuously while the outbox was nearly always empty.
- **Decision (owner):** one registered user and no expected growth within a year, so a low
  frequency is enough. Hourly was chosen over a longer interval because the cadence bounds the
  lag of a security action (Identity Platform disable and token revocation).
- **Change applied:** the Scheduler schedule of `pf-svc-user-identity-outbox-minute` was updated
  from `* * * * *` to `0 * * * *` (time zone `America/Santiago`; state `ENABLED`, verified with
  `gcloud scheduler jobs describe`). The resource keeps its historical `-minute` name. The Job
  itself, its IAM, and its code were not changed.
- **What the cadence does not affect:** access blocking. The status is written to the database
  first and the gateway proxy honors it within its 60-second cache (see
  `disabled-user-deployed-verification-2026-12-12.md`). Only the Identity Platform disable and
  refresh-token revocation can lag, by up to one hour; an operator can run the Job on demand.
- **Documentation updated:** `pf-svc-user` `docs/deployment.md` (Scheduler shape).
- **Not measured:** the cost after the change; the billing export to BigQuery enabled on
  2026-12-16 can confirm it. The reason a run takes 25 to 90 seconds with an empty outbox was not
  investigated.

## Remaining gates

- Validate deeper concurrent administrator transfer behavior if the release gate requires it.
- Complete formal IMP-021 Issue/Project closeout after the remaining evidence gates are resolved.
