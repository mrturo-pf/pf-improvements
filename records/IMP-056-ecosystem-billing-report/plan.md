# Plan: ecosystem billing report

Date: 2026-12-16

Status: planned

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

- [ ] In the new repository: tests for the report content with a known-day dataset, the threshold ladder including the boundary (equal, one peso below), only the highest crossed threshold per period and scope, `Decimal` and whole pesos, currency assertion, provisional and missing day labels, HTML escaping, fail-closed configuration.
- [ ] In the proxy: negative tests (valid user token, no token, Google token only in `Authorization`, every method including `OPTIONS` and `HEAD`, `/income` and `/user` still denied, the `reference` workload path unchanged; the `.`, `..`, `%2e` and `//` forms on `/user/internal`; a JWT-shaped Google-issuer token with a bad signature on `/billing/*` gives 401).
- [ ] In `pf-ops-billing`: a second run inside the minimum interval returns the counted `429`-class response and sends no email; deploy settings `--max-instances=1` and `--concurrency=1`.
- Files: `tests/contract/` and `tests/acceptance/` of the owning repositories.
- Exit: tests written and failing for the right reason.

### Step 4: the service (`pf-ops-billing`)

- [ ] [OP] Create the repository with branch protection and the standard required checks (tests and lint, build and scan, documentation language, documentation links); the organization-level `MAIL_*` secrets are inherited; create the runtime service account, the Secret Manager secret for the password, and the Parameter Manager parameter with the owner's thresholds.
- [ ] The service: one workload-only trigger route, `GET /health` (with `service` and `uptime_seconds` for the shared smoke test), the BigQuery queries with `maximum_bytes_billed` and a date filter, the report builder, the HTML email by SMTP with STARTTLS, `X-Request-ID`, structured logs with no amounts, `docs/api.md`.
- [ ] Compensating controls (contract section 6a): `--max-instances=1` and `--concurrency=1` on the service, and a best-effort in-memory minimum interval between runs that do work (value in `recommendation.md`, default 10 minutes; a request inside it returns a counted `429`-class response and sends no email).
- Files: the new repository, its `AGENTS.md`, README and `docs/api.md`.
- Exit: step 3 tests pass; first deploy private, with `run.invoker` for the proxy runtime identity and the billing deployer (the shared smoke test needs it); other holders are inventoried and documented.

### Step 5: shared deploy workflow (`pf-svc-common`), after `IMP-043`

- [ ] `deploy-reusable.yml`: a no-database mode and a generic extra-secret input, replacing the hard-coded per-repository branches where this item touches them. State the effect on every consumer and add a compatibility test.
- [ ] Update the primary-consumers list in `modules/pf-svc-common/AGENTS.md`.
- Files: `.github/workflows/deploy-reusable.yml`, its documentation and `AGENTS.md`.
- Exit: existing services deploy unchanged; the new service deploys through it.

### Step 6: proxy (`pf-svc-gateway-proxy`)

- [ ] The new backend URL is optional (like `user`); the allowed workload set is exactly `{reference, billing}`; the workload-only service rule as policy data, checked before introspection with the identical 403; the new scope in the catalog with an empty grant; the environment variable and IAM loop in its `deploy.yml`; tests of step 3.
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
