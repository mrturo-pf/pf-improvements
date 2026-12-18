# Plan: ecosystem billing report

Date: 2026-12-16

Status: released 2026-12-18 (accepted by the owner). Only criterion 11 remains before closing: record the 7-day cost, measured from 2026-12-25 for 2026-12-18 to 2026-12-24 (see Current state below)

Level: L

Scope: Ordered steps to deliver `pf-ops-billing`, the daily cloud-cost email, through the API Gateway and the proxy, triggered by `gcp-scheduler-runner`. Provisional until the brief is frozen and the recommendation is approved.

Related artifacts: `brief.md`; `records/IMP-029-scheduler-workload-authentication/contract.md`; `records/IMP-043-gateway-config-drift-check/plan.md`; `records/IMP-046-global-reference-write-authorization/brief.md`

Approved: 2026-12-16 by the owner (conversation)

Superseded-by: none

Effort estimate: about 4 to 6 days across repositories (inferred by the product review; the technical review did not estimate it), plus the owner's operator steps.

## Dependencies

- Blocked by: `IMP-029` released (verified in the generated context). `IMP-043` released before any step that changes the `pf-svc-common` gateway route map or the shared deploy workflow (the `pf-svc-common` lane order is `IMP-043`, then this item).
- Blocks: `IMP-046` (both change the proxy workload policy and its loader, so they never run in parallel; `IMP-046` is designed against the amended model).
- Position: the owner asked for Queue rank 1. The rank does not remove the dependency on `IMP-043`: steps 1 to 4, 6 and 8 start without `IMP-043`; step 5 (shared deploy) waits for it unless no `IMP-043` branch is open in `pf-svc-common` (consumers pin that workflow by commit); step 7 (route map) waits for `IMP-043` released; step 9 (runner) waits for the readiness gate (decision date 2026-12-23, see `recommendation.md` section 14). To keep this item moving, the owner may move `IMP-043` ahead of it in the Project, or accept a manual first deploy of the service.
- Lanes: `pf-svc-common`: `IMP-043`, this item, then `IMP-025` first slice, `IMP-047`, `IMP-050`. Proxy: this item, then `IMP-046`, `IMP-036`, `IMP-048`. `pf-postman`: this item, never in parallel with the `IMP-045` Postman change. The `pf-base` documentation change is one small edit and does not conflict with `IMP-053`, `IMP-054` or `IMP-055`.
- The service must exist before the proxy deploy: the proxy `deploy.yml` grants IAM per backend after its new revision serves, so a missing service fails that step late.
- Guard files under `.claude/` cannot be written by `pf-coder` (hardening status); this plan changes none. Contract and acceptance tests are written by `pf-tester` before implementation; `pf-coder` cannot write them.
- Numbering: "step" is the numbered items below.

## Steps

Each step is sized for one `pf-coder` run unless marked [OP] (owner action). Each step can be undone before the next one starts.

### Step 1: decisions and investigation (first)

- [ ] The owner answers the brief questions 1 to 9, or delegates them to the recommendation.
- [x] Partly done on 2026-12-16 with read-only commands, recorded in `investigation.md`: export schema, currency, Parameter Manager API and price, no parent organization, Secret Manager and Scheduler counts. Open: the export delay (needs current data), Parameter Manager roles, the partition column.
- [ ] [OP] Cloud Shell script, sanitized output (workflow "GCP access via Cloud Shell scripts"): export table schema (type of `cost` and `credits.amount`, `currency`, partitioning, bytes per query); export delay from `export_time` (needs at least 7 days of data, so the measurement completes after 2026-12-23; the recommendation starts with the schema and currency and records the delay when it is available); billing account currency; whether BigQuery is inside a VPC Service Controls perimeter; Parameter Manager API, location, price and role; Secret Manager and Artifact Registry free-tier use; Cloud Scheduler job count.
- [x] [OP] The free GCP Budget with email alerts, as an interim hedge until this item is released (the owner's action; zero code). Done 2026-12-16: an existing monthly budget of 10,000 CLP on the whole billing account, thresholds from 10 to 200 percent, default administrator notification (read through the API; whether the email reaches the owner is unconfirmed until a threshold is crossed). It is a backstop and does not replace this item: the service still gets implemented.
- [x] [OP] Confirm the runner repository `main` branch protection, or record the owner's acceptance of the risk. Done 2026-12-16: protected (pull request required, no force-push or deletion, administrators included, no required status check because its workflow runs only on push).
- Files: `records/IMP-056-ecosystem-billing-report/` (sanitized results, the recommendation).
- Exit: results recorded; recommendation drafted and its decision gate passed (product, then technical, then the owner).

### Step 2: IMP-029 contract amendment (`pf-improvements`)

- [ ] Amend `records/IMP-029-scheduler-workload-authentication/contract.md`: the allowed workload set `{reference, billing}`; `/income/*` and `/user/*` permanently denied; the workload-only rule as policy data per service; the new scope namespaced and disabled at first; the backend caller verification (brief question 3). Draft ADR-A to ADR-E decisions the owner records (the Job alternative rejected by the owner, the closed set, the platform-operations class, the deploy modes, money and delivery).
- [ ] Technical review as a security contract change, before any code.
- Files: the contract, this record, the ADR drafts.
- Exit: amendment reviewed and approved by the owner.

### Step 3: contract and acceptance tests first (`pf-tester`)

- [x] (done 2026-12-16, uncommitted in `pf-ops-billing`) In the new repository: tests for the report content with a known-day dataset, the threshold ladder including the boundary (equal, one peso below), only the highest crossed threshold per period and scope, `Decimal` and whole pesos, currency assertion, provisional and missing day labels, HTML escaping, fail-closed configuration.
- [x] (done, merged with proxy PR 49) In the proxy: negative tests (valid user token, no token, Google token only in `Authorization`, every method including `OPTIONS` and `HEAD`, `/income` and `/user` still denied, the `reference` workload path unchanged; the `.`, `..`, `%2e` and `//` forms on `/user/internal`; a JWT-shaped Google-issuer token with a bad signature on `/billing/*` gives 401).
- [x] (done, uncommitted) In `pf-ops-billing`: a second run inside the minimum interval returns the counted `429`-class response and sends no email; deploy settings `--max-instances=1` and `--concurrency=1`.
- Files: `tests/contract/` and `tests/acceptance/` of the owning repositories.
- Exit: tests written and failing for the right reason.

### Step 4: the service (`pf-ops-billing`)

- [x] [OP] (done 2026-12-16: repository, protection, `GCP` environment, secret scanning, Artifact Registry repo with vulnerability scanning disabled, runtime service account, SMTP secret, thresholds parameter) Create the repository with branch protection and the standard required checks (tests and lint, build and scan, documentation language, documentation links); the organization-level `MAIL_*` secrets are inherited; create the runtime service account, the Secret Manager secret for the password, and the Parameter Manager parameter with the owner's thresholds.
- [x] (written and green locally, not yet committed or reviewed again after the fixes) The service: one workload-only trigger route, `GET /health` (with `service` and `uptime_seconds` for the shared smoke test), the BigQuery queries with `maximum_bytes_billed` and a date filter, the report builder, the HTML email by SMTP with STARTTLS, `X-Request-ID`, structured logs with no amounts, `docs/api.md`.
- [ ] Compensating controls (contract section 6a; the in-memory interval is in the code, the deploy flags are NOT delivered yet because the shared workflow fixes 2 instances and concurrency 80, so step 5 must add them): `--max-instances=1` and `--concurrency=1` on the service, and a best-effort in-memory minimum interval between runs that do work (value in `recommendation.md`, default 10 minutes; a request inside it returns a counted `429`-class response and sends no email).
- Files: the new repository, its `AGENTS.md`, README and `docs/api.md`.
- Exit: step 3 tests pass; first deploy private, with `run.invoker` for the proxy runtime identity and the billing deployer (the shared smoke test needs it); other holders are inventoried and documented.

### Step 5: shared deploy workflow (`pf-svc-common`), after `IMP-043`

- [ ] `deploy-reusable.yml`: a no-database mode, a generic extra-secret input (the service reads `PF_OPS_BILLING_SMTP` from an environment variable, so it must be mounted with `--set-secrets`), inputs for `--max-instances=1` and `--concurrency=1`, and a push trigger in the service `deploy.yml`, replacing replacing the hard-coded per-repository branches where this item touches them. State the effect on every consumer and add a compatibility test.
- [ ] Update the primary-consumers list in `modules/pf-svc-common/AGENTS.md`.
- Files: `.github/workflows/deploy-reusable.yml`, its documentation and `AGENTS.md`.
- Exit: existing services deploy unchanged; the new service deploys through it.

### Step 6: proxy (`pf-svc-gateway-proxy`)

- [x] (done: proxy PR 49 merged and deployed by the owner, unverified by the agent) The new backend URL is optional (like `user`); the allowed workload set is exactly `{reference, billing}`; the workload-only service rule as policy data, checked before introspection with the identical 403; the new scope in the catalog with an empty grant; the environment variable and IAM loop in its `deploy.yml`; tests of step 3.
- [ ] Update `modules/pf-svc-gateway-proxy` `AGENTS.md` Contracts and the `workload_policy.py` docstring.
- Files: `main.py`, `workload_policy.py`, `deploy.yml`, its documentation, operations guide and `AGENTS.md`.
- Exit: proxy tests pass; no grant yet, so the route returns 403.

### Step 7: gateway route map (`pf-svc-common`), after `IMP-043`

- [ ] [OP] Add the route to the gateway OpenAPI and apply it with the `IMP-043` procedure, with its rollback.
- Exit: the route exists at the gateway and returns 403 to every caller (the scope has no grant).

### Step 8: enabling pull request (proxy)

- [ ] Precondition [OP]: the IAM items of contract section 6a are recorded (the `get-iam-policy` output with no `allUsers` or `allAuthenticatedUsers` binding, and the holder inventory including `setIamPolicy` holders and token minters or impersonators of the billing deployer).
- [ ] [OP] Ordering: set the GitHub variable `BILLING_URL` for the proxy deploy only after `pf-ops-billing` exists and the proxy deployer may set its IAM policy; otherwise the IAM step of the proxy deploy fails after the proxy is already deployed with the variable. Proxy pull request 49 (step 6) keeps `BILLING_URL` optional, so merging it changes nothing while the variable is empty.
- [ ] [OP] Grant the scope to the `scheduler-runner` principal in a separate reviewed pull request; the identity values come from the deployment environment, not from git.
- Exit: a controlled call as the runner returns 200; the user and no-token cases return 403.

### Step 9: runner endpoint (`gcp-scheduler-runner`)

- [ ] Add the endpoint to the runner's `ENDPOINTS` in its own `deploy.yml` (`google_oidc`, the gateway audience, `max_attempts` 1, a timeout below the gateway deadline), following that repository's own rules and confirmed branch protection.
- Exit: the next scheduled run calls the route; rollback is removing the endpoint.

### Step 10: Postman and `pf-base` documentation

- [ ] `pf-postman`: the contract catalog and negative cases, after the proxy step and never in parallel with the `IMP-045` Postman change.
- [ ] `pf-base`: the root `AGENTS.md` repository map, ownership and documentation-contract lists, the platform-operations class, the trusted-caller rule if it changes, and `python3 scripts/update-workspace.py` for `modules/INDEX.json`.
- Exit: documentation validation passes in each repository.

### Step 11: validation, release and acceptance

- [ ] `pf-reviewer` on each diff, `pf-security-reviewer` in parallel (security triggers match), and `pf-domain-reviewer` recommended for the money and threshold rules.
- [ ] A controlled run with a known-day dataset proves the report numbers (criterion 1); the negative cases prove criteria 2 and 3.
- [ ] After 7 days of operation: record the measured cost (criterion 11).
- [ ] Acceptance gates: technical, then product, then the owner.

## Change log

- 2026-12-16: created from the intake review and the owner decisions of the brief; nothing implemented.
- 2026-12-16: the owner approved the brief, plan, recommendation and amendment draft; `IMP-043` goes first in the Project; on 2026-12-23 the fallback is shipping with the "no settled day" label; the missing December data was investigated read-only (`investigation.md`); the runner `main` branch is to be protected by the owner; the free GCP Budget exists (see step 1), the runner `main` branch is protected, and `IMP-043` is rank 1 and this item rank 2 in the Project; the Budget is a backstop, not a replacement for this item.
- 2026-12-16: product and technical gates returned APPROVED WITH CONDITIONS; step numbering unified with `recommendation.md` (section 9 now uses these numbers); `brief.md` Amendment 2 added; the amendment draft revised; the owner's approval and the free GCP Budget date are pending.
- 2026-12-16: read-only investigation recorded in `investigation.md`; the recommendation and the IMP-029 amendment draft added (`recommendation.md`, `contract-amendment-draft.md`); the brief received a dated Amendment 1 for the export range and the invoker holders. The recommendation adds a readiness step (December data present for 7 days) before the runner endpoint step.
- 2026-12-16 technical and security review of amendment 1: APPROVED WITH CONDITIONS and FINDINGS (no High); the conditions were applied as editorial corrections plus the owner's renewed G5 waiver.
- 2026-12-16: the service renamed to `pf-ops-billing` and the alert rule changed to the highest crossed threshold, as in the brief; the plan stays `Approved: pending` until the recommendation gate.
- 2026-12-16: IMP-043 released; the IMP-029 amendment 1 merged (`pf-improvements` PR 115, `pf-base` PR 118); proxy step 6 implemented and reviewed (PR 49, merged by the owner); `pf-ops-billing` repository bootstrapped (PR 1) with `main` protection and the standard checks.
- 2026-12-16: cloud resources created with the owner's approval (identifiers are not recorded here): Artifact Registry repository with vulnerability scanning disabled (the Container Scanning API stays disabled), runtime service account with `bigquery.jobUser` and read on the billing export dataset, Secret Manager secret `PF_OPS_BILLING_SMTP` (version 1) readable only by that account, and the Parameter Manager parameter `pf-ops-billing-config` (version `v20261216-01`, 17 monthly total thresholds: warnings 2500, 5000, 7500 and criticals 10000 to 100000). The parameter read is granted through a project-level `parameterViewer` binding conditioned on the parameter name, because the API offers no per-parameter IAM; the condition is not yet proven by a real read.
- 2026-12-16: 301 contract and acceptance tests written first by `pf-tester`; service implemented by `pf-coder`; `pf-reviewer` (CHANGES NEEDED), `pf-security-reviewer` (FINDINGS, no High) and `pf-domain-reviewer` (NEEDS INFORMATION: no financial-rules registry exists, no High or Medium discrepancy against the spec) returned; 34 more tests written for the findings and the fixes applied. Local state: 371 tests pass, `make check` and the documentation check pass. Nothing committed. These agent verdicts are reports, not approvals; the acceptance gates are still to run.
- 2026-12-17: owner decision: the minimum interval is armed when the email send is attempted (see `recommendation.md` sections 4, 5, 13 and contract section 6a); the contract test change was approved; the step 5 design and the added error codes and counters are recorded in `recommendation.md` section 8.
- 2026-12-17 (afternoon and evening): step 5 merged (`pf-svc-common` PR 84, then PR 85 for the gcloud missing-service wording), deployer and Workload Identity condition created with the owner's approval, first deploy of `pf-ops-billing` (PRs 4 to 7), IAM inventory (`iam-inventory-2026-12-17.md`), route map applied (`pf-svc-common` PR 86; `route-map-apply-2026-12-17.md`), `BILLING_URL` set and the proxy redeployed, the `billing.report` grant merged (`pf-svc-gateway-proxy` PR 51), the runner endpoint merged (`gcp-scheduler-runner` PR 17), and the first real runs (`first-real-run-2026-12-17.md`). Steps 7 to 9 done; steps 10 and 11 pending.

- 2026-12-18: acceptance gates ran (technical and product, both APPROVED WITH CONDITIONS, no disagreement). Owner decisions recorded from the conversation of this date:
  - Runner step (Amendment 2, criterion 13): exception accepted for the runner endpoint merged on 2026-12-17, when the export held data only up to 2026-12-05. Evidence: the export has since reached 2026-12-18 and the 2026-12-18 report ran without the stale label.
  - Readings accepted: criterion 1 is met with real data (settled day 2026-12-15 matches the export exactly, `export-crosscheck-2026-12-18.md`), the 2026-12-17 production email with a missing day, and the acceptance tests, instead of a controlled known-day dataset. Criterion 2's "direct Cloud Run call" excludes holders of a project-level invoke role, under the contract 6a waiver (the owner account holds `run.routes.invoke`). Cases not tested: a PF user token, a direct call with a Google token, a controlled run with a known-day dataset, a no-rows day in production.
  - Status: the improvement stays released, not closed, until the 7-day cost (criterion 11) is recorded after 2026-12-25 with the limit that the figure is an upper bound shared with other Cloud Run services (Todoist reminder created for that date).
  - Evidence added: `export-crosscheck-2026-12-18.md`, `negative-cases-2026-12-18.md` (negative cases, log check, criterion 9 IAM read-back of the runtime account).
  - Criterion 8 (2026-12-18, owner): the exposure of the threshold values already in public git (`plan.md` log of 2026-12-16 and the example in `brief.md`, on `origin/main` of `pf-improvements`) is accepted with this date; no history rewrite and no removal. Criterion 8 is met with this exception. Not decided: whether `export-crosscheck-2026-12-18.md`, which names one threshold and real totals, is sanitized before its commit.
  - Protected tests (2026-12-18, owner): the edits to `tests/contract/` and `tests/acceptance/` are approved as they are: `2a7c6a9` (new `test_review_interval_logging_config.py` and `test_stale_no_watermark.py`, additions to `test_review_parameter_reader.py`) and `bb0571c` (narrower scan in `test_no_leaks.py`, reviewed as technically sound by the technical gate). `export-crosscheck-2026-12-18.md` stays unsanitized.
  - Final acceptance (2026-12-18, owner): IMP-056 is approved with criterion 11 deferred. The 7-day cost is measured from 2026-12-25 and recorded in this change log with the stated limit (upper bound shared with other Cloud Run services); the improvement stays `released`, not `closed`, until then. Deferring it leaves no gate to catch a higher-than-estimated cost before the measurement; the owner accepted that.
  - Intake of 2026-12-18 on the findings of the reviews: (a) lockfile and image digest are decided under `IMP-050` (amended; `pf-ops-billing` added); (b) the `gcp-auth` key fallback and the unpinned checkout are `IMP-057` (new) and `IMP-025` first slice (widened); (d) is the same checkout gap, in `IMP-025`. (c) The minimum interval armed only at send time is accepted by the owner as a residual risk: a failure before the send does not arm it, so a caller allowed to invoke the route can repeat the query. Bound per call: at most 1 GiB billed (`MAX_BYTES_BILLED`) and no email, with max instances 1 and concurrency 1 on the deployed service. The caller-trust part is tracked in `IMP-036` (`pf-ops-billing` added to its scope).
  - Still open for the owner: records for the `gcp-auth` fallback, the lockfile and image digest, and the minimum-interval risk.

## Current state (2026-12-18)

Released and accepted by the owner on 2026-12-18 (technical and product gates APPROVED WITH CONDITIONS, conditions settled in the change log above). **The only thing left to close the improvement is criterion 11:** measure the cost of 7 days of operation (2026-12-18 to 2026-12-24, from 2026-12-25, method in `negative-cases-2026-12-18.md`), state that the figure is an upper bound shared with other Cloud Run services, and record it in the change log. The owner's calendar has an event for 2026-12-25.

Not pending for this improvement, by decision or because they have their own record: the untested cases accepted by the owner (a PF user token, a direct call with a Google token, a no-rows day in production, a controlled known-day dataset run, the live response body); the `gcp-auth` fallback and the legacy keys (`IMP-057`); lockfile and image digest (`IMP-050`); the trust scope of `pf-ops-billing` (`IMP-036`); the minimum-interval residual risk (accepted, change log of 2026-12-18); the `[critical]` subject staying as is. Unowned and outside this improvement: the IAM cleanups of item 10 below, the unused gateway configurations, and the 2026-12-23 Trivy entry of `pf-svc-user`.

The section below is the historical list of 2026-12-17; where it conflicts with this section, this section wins.

## Progress and pending (rewritten 2026-12-17 evening, facts verified that day unless marked)

Done and verified: steps 1 to 9.

- Step 5: `pf-svc-common` PR 84 (no-database mode, `max_instances`, `concurrency`, `allow_first_deploy`) and PR 85 (tolerates the current gcloud "could not be found" wording on a first deploy).
- Deploy: `pf-ops-billing` deploy caller wired and the real identifiers committed (PRs 4 to 7); `allow_first_deploy` removed after the first deploy; the service is private, max instances 1, concurrency 1.
- Cloud (owner approval 2026-12-17, run by Claude Code with `gcloud`): `pf-ops-billing-deployer` created with `run.admin` and `artifactregistry.writer` at project level, `serviceAccountUser` on the runtime account only, Workload Identity for the repository; the repository added to the provider attribute condition.
- IAM inventory (contract section 6a precondition): recorded in `iam-inventory-2026-12-17.md`. The service policy has exactly one binding, `run.invoker` for the proxy runtime account.
- Step 7: route map applied (`pf-svc-common` PR 86), evidence in `route-map-apply-2026-12-17.md`; the write-side `gcloud` flags verified.
- Step 8: `BILLING_URL` set in the `GCP` environment of `pf-svc-gateway-proxy` and the proxy redeployed (route returned 403, as expected before the grant); `billing.report` enabled and granted to `scheduler-runner` (`pf-svc-gateway-proxy` PR 51).
- Step 9: runner endpoint added (`gcp-scheduler-runner` PR 17): same host and workload auth as `reference/sync`, `max_attempts` 1, timeout 120 s, run in parallel with the others.
- First real runs, from manual runs of the Scheduler job (`first-real-run-2026-12-17.md`): run 1 failed with 503 `config_unavailable`; the cause was the Parameter Manager IAM condition (project number only); fixed by adding the project-ID form; run 2 sent the report (12 services, 0 alerts, 0 critical, `lag_hours=282`, 10 MiB billed).
- Hardening: 100% line and branch coverage required and merged in `pf-ops-billing`, `pf-svc-gateway-proxy`, `pf-sheets` and the `pf-svc-common` scripts.
- The `secrets.txt` in the runner checkout was removed by the owner.

Pending, in order:

1. Stale export data: closed 2026-12-17. Cause confirmed as the export backfill in progress, not a table fault: on 2026-12-17 about 18:08 UTC the table held 7,252 rows with continuous usage from 2026-10-01 to 2026-12-05 (it was 2026-11-07 the evening before). Nothing to fix; wait for the load to reach the current date. The 2026-12-23 owner rule still applies if December is not complete by then.
2. First email: arrived 2026-12-17 (owner, 14:49 local, from the run 2). Seen on the phone, top part only: subject `[stale] [PF] Cloud cost 2026-12-17 <request id>`; sections Stale export (last export 2026-12-05), Latest settled day ("no settled day in the last 7 days"), Yesterday 2026-12-16 ("missing (not yet exported)" plus the provisional note), Week to date (Total missing, "3 of 3 days missing"). Not yet read: the rest of the body (thresholds, alerts, services). Closed for the lag label; re-read a full email once December data is loaded.
3. Configuration read log: closed 2026-12-17. `pf-ops-billing` PR 8 (merged and deployed, owner) logs `config_read_failed error_type=<X> status=<code>` (`status=None` for a non-HTTP error); the response body is never logged. Not verified by a real failing read in production.
4. Documentation: closed 2026-12-17. Parameter Manager part: `pf-ops-billing` PR 9 (merged; `parameterViewer` is the only role needed, and the condition accepts the project number and the project ID). Gateway configurations, read-only checks the same day: 7 API configurations under the one API, 1 in use by the gateway (the other 6 are older, dated 2026-11-29 to 2026-12-12); the service quota list for `apigateway.googleapis.com` has no limit on the number of configurations (only APIs per project, gateways per region, and request rates); the billing export (usage up to 2026-12-05) has four API Gateway SKUs, all network egress, totalling about 0.29 CLP, and none for configuration storage. Not verified: Google's published pricing for stored configurations (no SKU appears, which supports no charge). Not done: deleting the 6 unused configurations (owner decision).
5. Step 10: closed 2026-12-17. `pf-postman` PR 35 (merged, collection synced): the `pf-ops-billing` folder with the workload-only request, a `pf-ops-billing-workload-token` variable (empty), and the docs; the negative cases are NOT in Postman because the `pf-postman` rules keep error cases in tests and API docs. `pf-base` PR 120 (merged): README table, list, diagram and relations, and the `AGENTS.md` row now links the real file (the map, ownership and contract lists were already done by PR 118 and 119); `update-workspace.py` run, `modules/INDEX.json` is untracked.
6. Step 11, partly done 2026-12-17.
   - Done: the three reviewers ran on `main` of the billing service and the billing parts of the proxy, runner, `pf-svc-common` and Postman. `pf-reviewer`: CHANGES NEEDED (3 Medium, 4 Low, no High). `pf-security-reviewer`: FINDINGS (2 Medium, 3 Low, no Critical or High; no secrets, no injection path, SQL bound, STARTTLS verified, proxy and runner path as designed). `pf-domain-reviewer`: NEEDS INFORMATION (no High or Medium discrepancy; the financial rules registry does not exist, so the rules are checked only against the brief and recommendation, never against Google's documentation).
   - Fixed and merged (owner, deployed): `pf-ops-billing` PR 10 (log field `unmatched_thresholds`, a count only; README and `deploy.yml` no longer say "bootstrap skeleton"; docs list the service's own 404 and 405) and PR 11 (the calls of one step share its timeout; the SMTP worst case is documented, with no global kill on purpose).
   - Not fixed, by decision: (a) no committed `uv.lock`, base image without digest, `>=` ranges (owner decision pending; same in `pf-svc-user` and the proxy); (b) `pf-svc-common` `gcp-auth` falls back to the long-lived `GCP_SA_KEY` when Workload Identity fails (silent fallback, shared by every service, found by the security review, not an IMP-056 defect: to be raised as its own improvement); (c) the minimum interval does not cover failures before the send (the recorded residual risk of contract 6a); (d) the deploy job checks out `pf-svc-common` without a `ref`, which undoes the SHA pin for the composite actions; the docs workflows use `@main`; (e) a NULL `cost` would drop its credit (inferred, not seen in data); (f) the first token refresh may ignore the per-call timeout (inferred).
   - Protected tests: `tests/acceptance/test_no_leaks.py` and `tests/contract/` were edited after the first owner approval, which covers only one rename; the owner confirms whether the later edits were approved.
   - Checked live the same night, read-only (owner approval): the service IAM policy has one binding, `run.invoker` for the proxy runtime account, no public member; the revision has max instances 1, concurrency 1 and the dedicated runtime account; the Workload Identity provider condition requires the owner, the five repositories, `refs/heads/main` and the `GCP` environment; `main` of `pf-ops-billing` requires a pull request, the four checks, strict mode, admins included, and blocks force pushes and deletion. Export data (about 13,000 rows, 2026-10-01 to 2026-12-09): no NULL `cost`, every credit negative (971 rows, none positive or zero, none on a NULL cost), one currency (CLP), `cost_type` only `regular` and two `rounding_error` rows (one negative). That closes inferences (e) and the credit sign assumption of the domain review for the loaded data; it does not cover rows not loaded yet.
   - Still pending: the controlled run with a known-day dataset (criterion 1) and the negative cases (criteria 2 and 3), blocked until the export backfill reaches December; the live checks the reviewers could not do (IAM policy of the service, WIF conditions, deployed values, branch protection); after 7 days the measured cost (criterion 11); acceptance gates: technical, then product, then the owner.
7. Open owner decisions: should a `[critical]` caused only by the provisional yesterday show in the subject; should a service scope with no rows count as unmatched (new response field); `Dockerfile` lockfile and base-image digest.
8. Closed 2026-12-17: `FINANCIAL_DATA_HTTP_PROXY` is set to an empty value by the shared deploy workflow (`pf-svc-common` `deploy-reusable.yml`, `ENV_VARS_ARG="FINANCIAL_DATA_HTTP_PROXY="`) for every service; the billing service ignores it. Harmless, left as is.
9. Side effects to remember: every manual run of the Scheduler job executes the whole runner (Todoist, `reference/sync`, the runner summary email), not only billing. The scheduled run is daily at 04:30 UTC.
10. Cleanups outside this improvement: project IAM bindings that name deleted service accounts, and `firebase-adminsdk` holding `serviceAccountTokenCreator` at project level.
11. Date: 2026-12-23, removal or renewal of the `pf-svc-user` Trivy ignore entry.

Uncommitted in this checkout: this file and the three evidence files in this folder.
