# Plan: scheduler workload authentication

Date: 2026-12-05

Revalidated: 2026-12-12 (against the code and the roadmap; see the change log)

Status: implemented and deployed (proxy revision `pf-svc-gateway-proxy-00044-4mx`, runner revision `gcp-scheduler-runner-00040-vqc`); B2 passed on 2026-12-14; both acceptance gates returned ACCEPT WITH CONDITIONS and the owner approved them on 2026-12-14; open: merge of the pending proxy, reference and improvements PRs, the deploy run ID and approval record for runner revision `00040-vqc`, the checklist rows marked open, the `latency_ms` production evidence (follow-up), and the Google service agent holding `run.invoker` on the proxy (follow-up)

Level: L

## Revalidated baseline (2026-12-12)

Verified in the code and the artifacts on this date:

- `IMP-021` and `IMP-009` are released; neither is an open prerequisite any more.
- `pf-svc-gateway-proxy` has one path: every proxied route needs a verified Identity Platform user token (`main.py:_user_context`, called from `forward`). The `USER_CONTEXT_REQUIRED` switch was removed on 2026-12-12 (proxy PR #43), so a missing token is always `401`. There is still no workload branch. The user-context cache is keyed by `sub` only (`IMP-042` fixes that and must merge before this work touches `_user_context`).
- In the API Gateway route map (`pf-svc-common/gateway/openapi/pf-svc-gateway-proxy.json`), `POST /reference/sync` and all other `/reference/*` and `/income/*` routes have **no** `security` entry. Only 12 `/user/*` operations use the `identity_platform` definition. The gateway forwards the caller's `Authorization` value in `X-Forwarded-Authorization` and sends its own OIDC token to the proxy, so the proxy is the only place that can verify a workload token without changing the gateway configuration.
- `pf-svc-reference` `/sync` has no application-level caller check. It relies on Cloud Run IAM and on the proxy. The `X-API-Key` was retired by `IMP-021`; the route map still lists an `X-API-Key` parameter on `/reference/sync` as a leftover (`IMP-037`).
- `gcp-scheduler-runner` is **not** under `modules/` and is not in the repository map of the root `AGENTS.md`. It lives at `../gcp-scheduler-runner`, has no `AGENTS.md`, and has not changed since 2026-11-28. `HTTPExecutor.execute_request` still sends only the configured headers and mints no Google token.
- No non-production environment exists (deferred by owner decision in `IMP-021`). The previous plan relied on one.
- Scope grew by owner decisions: the same principal and scope contract must also serve `IMP-045` (`pf-sheets` export as a workload) and `IMP-046` (deny global reference writes to ordinary users).

## Coordination gates

- [x] Coordination Issue exists (`pf-base#55`) and is linked in the manifest.
- [x] Project queue rank matches the roadmap: the Project already has this item at rank 1 (checked 2026-12-12); the Project keeps one rank per item, so Phase B at order 3 is tracked in the roadmap and this plan. The old "immediately after `IMP-021`" rule is obsolete.
- [x] [OP] GCP inventory: the dedicated runner service account, `run.invoker` holders, timeouts, and scheduler values are recorded in `contract.md` section 12 (2026-12-12); the three `GCP` environment variables exist in `pf-svc-gateway-proxy` (see the change log).
- [x] [OP] Roadmap order 0: last successful reference sync and the `pf-sheets` Apps Script logs, before anything is enabled. (superseded by the B3 baseline; the owner accepted this on 2026-12-14)
- [ ] Optional: record sanitized evidence of the current failing call. The proxy now answers `401 "User authentication required."` when no token is present and `"Invalid user authentication."` for a malformed or non-user token, so the 2026-12-05 message does not identify the case by itself.
- [x] Owner decisions recorded in the brief (2026-12-12): reference option (b) (decided after the contract design); the runner is an external dependency listed in the root repository map with minimal rules; the runner JSON deploy key is a follow-up (`IMP-025`); the owner operates the rollback in a low-use window; no route-map change.
- [x] [OP] Before enabling: runner service account, `run.invoker` holders, and the reference timeout recorded, sanitized, in `contract.md` section 12 (holders on reference are only the proxy and income accounts, which satisfies option (b)).
- [x] Before any runner change: the runner repository (`mrturo/gcp-scheduler-runner`, public) has **no branch protection on `main`** (checked 2026-12-12). Owner decision (2026-12-12): the risk is accepted; no required checks are enabled, and runner changes are merged directly to `main`. This is an explicit exception to the shared protected-`main` workflow, because the runner is an external dependency (root `AGENTS.md`); the runner's tests and its 100% coverage gate still run locally before each change.

## Contract and policy design (no code; one contract for `IMP-029`, `IMP-045`, `IMP-046`)

- [x] Add the contract section to this record (brief A1-A5). Define the principal model: principal types (user, workload), the workload identity (service-account email), the audience, and a scope per operation (at least `reference.sync`, `reference.export`, `reference.write`). `IMP-045` and `IMP-046` consume it; they must not choose their own.
- [x] Define how the proxy verifies a workload token (Google issuer, audience, expiry, `email_verified`, service-account email against an explicit allowlist) and where it reads it (`X-Forwarded-Authorization`, then `Authorization`, as today). The classification happens in `forward` before `_user_context`, and the two paths are mutually exclusive.
- [x] Define the trusted proxy-to-reference system-principal header/context; the proxy never forwards caller-supplied equivalents. Reference option (b) is decided: the IAM-only boundary is recorded as residual risk and enforcement moves to `IMP-046`; a header-presence check is never allowed.
- [x] State that `IMP-029` is additive for users: `/sync` stays reachable by an ACTIVE user until `IMP-046`.
- [x] Fix the verification rules: classification by issuer, `verify_oauth2_token` with a dedicated audience distinct from every Cloud Run URL, `email_verified`, allowlist by email and unique ID, gateway service account excluded, exact method/path matching, `401` versus `403` shapes.
- [x] Set the runner `/sync` timeout from a measured or estimated worst case, at or below the 300 s gateway deadline.
- [x] Define the operation policy schema: environment-specific, explicit, deny by default, with the exact route allowlist (`reference.sync` first) and an explicit denial of income, user, and workspace routes.
- [x] Define the runner's typed outbound OIDC configuration (audience, token source, timeout, `Authorization` conflict rule, token only for configured PF endpoints, no retry on `401`/`403`). Add the runner to the root `AGENTS.md` repository map as an external dependency with these minimal rules (a `pf-base` change). (evidence: `contract.md` section 7 "Runner outbound contract"; root `AGENTS.md` paragraph on `gcp-scheduler-runner` as an external dependency, right after the repository map table)
- [ ] Update the `pf-svc-reference` `docs/api.md`, the proxy docs, and the `pf-postman` contract according to each repository's local rules. The `pf-sheets` documentation belongs to `IMP-045`. (open: reference PR #42, proxy PR #47 and `pf-postman` PR #34 are merged per `git log` on each checkout, but the Postman negative-case deviation of the B9 evidence section is still unconfirmed by the owner)

## Implementation (after the design is approved and `IMP-042` is merged)

Proxy first, then reference, then the runner, as in the roadmap.

- [x] Proxy (B1): workload-principal classification and fail-closed authorization before `_user_context`, with an empty policy; the user path, introspection, cache, trusted user headers, and cross-user denial stay unchanged. New principal headers stay out of the forwarded-header list, with a test. Deploy and run the B1 checks.
- [x] Reference (option (b), documentation only): state the workload path and the residual risk in `docs/api.md` and fix it on `lookback_days`; no enforcement code.
- [x] Runner: short-lived OIDC token acquisition per request for the dedicated audience, only for configured PF endpoints; never persisted, never in logs, results, or email; remove the retired `X-API-Key` setting on the sync endpoint; update the runner README (B9).
- [x] Proxy (enabling step, after the runner is deployed): a separate PR that enables the `reference.sync` allowlist.
- [x] The runner account gets no IAM grant (it mints its own token); its deployer gets one narrow `actAs` on that account (owner decision). No database-owner or shared identities. (O3 is moot: the runner already had a dedicated service account, see the 2026-12-12 GCP inventory entry)
- [x] Add a test seam: a local fake token verifier so the negative matrix runs without a non-production environment.

## Validation matrix

- [x] Runner: valid audience token acquisition and outbound request.
- [x] Runner: missing ADC, token-mint failure, timeout, and malformed endpoint configuration fail safely. (evidence: covered by tests `test_mint_failure_sends_no_request_and_leaks_nothing` (connection error, timeout, HTTP 500/404, empty body) and `test_invalid_auth_block_is_rejected` in `gcp-scheduler-runner` `test/http_executor/test_workload_auth_request_http_executor.py`, plus `test/config/test_workload_auth_config.py`; coverage by test, not a production run)
- [x] Proxy: missing, malformed, expired, wrong-audience, wrong-issuer, unknown-principal, and insufficient-scope tokens are rejected.
- [x] Proxy: a valid scheduler principal can invoke only the allowlisted operation.
- [x] Proxy: a valid user token still follows user introspection and still reaches `/sync` (no workload-only routes exist in this item; `IMP-046` changes that). (accepted as covered by test `test_user_sync_still_carries_user_headers_only`, not a production run; earlier note: the recorded user-token check was on an income route, not on `/reference/sync`).
- [x] Proxy: a request with no caller token, carrying only the gateway's own Google token in `Authorization`, is `401`; path-normalization bypasses are denied.
- [x] Proxy: introspection call count is asserted as zero on the workload path.
- [x] Proxy: a valid workload calling an income or user route is denied (B4).
- [x] Workload requests leave the `USR_` record count unchanged before and after the run (B5; see the evidence section at the end).
- [x] Proxy: workload requests never emit `X-PF-User-ID`, `X-PF-User-Status`, or call user introspection; a caller-supplied equivalent is dropped. (covered by tests `test_valid_workload_sync_is_forwarded_with_principal_headers` in `pf-svc-gateway-proxy` `tests/test_workload_auth.py`; coverage by test, not a production run)
- [x] Reference (option (b)): income's direct reads from reference keep working and reference ignores the `X-PF-Principal*` headers. (open: no reference or income test naming `X-PF-Principal` was found; only the documented option (b) behavior in `contract.md` section 6 exists) (closed by the merged PRs of the 2026-12-14 record: reference #43 and proxy #48)
- [x] Rollback proof (B8, emergency path, done 2026-12-13; see the evidence section at the end): reverting the enabling PR or shifting to the named revision denies the next workload call, and re-enabling restores it.
- [x] A missing or malformed `WORKLOAD_AUDIENCE` or policy (including a policy mangled by comma splitting in `--set-env-vars`) denies workloads, does not fail at startup, and leaves the user path working. (open: the user path is asserted to keep working only for an empty audience, an invalid policy and bad identity variables, not for a missing or comma-containing audience, and startup with a missing `WORKLOAD_AUDIENCE` is not exercised, only the policy module import with an empty environment; covered by tests `test_invalid_workload_audience_is_401`, `test_invalid_audience_does_not_affect_users`, `test_invalid_policy_denies_workloads_but_not_users`, `test_bad_identity_configuration_denies_workloads_not_users` and `test_policy_module_imports_without_any_environment` for the denial and the remaining user-path cases) (closed by the merged PRs of the 2026-12-14 record: reference #43 and proxy #48)
- [x] Both Google issuer forms are accepted, an unknown issuer is `401`, and an unknown principal and an allowlisted principal without the scope get the same response. (covered by tests `test_valid_workload_sync_is_forwarded_with_principal_headers`, `test_unknown_issuer_goes_to_the_user_path` and `test_denial_for_unknown_principal_equals_missing_scope` in `pf-svc-gateway-proxy` `tests/test_workload_auth.py`; coverage by test, not a production run)
- [x] The workload path never reads or writes `_user_context_cache`, and policy matching uses the exact forwarded path string. (covered by tests `test_valid_workload_sync_is_forwarded_with_principal_headers` (runs under a `_TrippedCache` that fails on any cache access), `test_granted_runner_is_limited_to_the_exact_sync_route` and `test_missing_raw_path_in_scope_is_denied` in `pf-svc-gateway-proxy` `tests/test_workload_auth.py`; coverage by test, not a production run)
- [x] Repeated sync calls are safe and observable (retries, duplicates).
- [x] B3 data check (done 2026-12-13, see the status update below): sanitized count of missing dates per series from the last successful sync (order 0) to today, before and after the run.
- [x] Postman and integration tests cover positive and negative cases without committed credentials. (open: no `POST /reference/sync` negative cases in Postman by the unconfirmed B9 deviation; negative cases live in `tests/test_workload_auth.py`) (the owner accepted the Postman deviation on 2026-12-14: negative cases live in `tests/test_workload_auth.py` per the `pf-postman` invariant)
- [ ] Sanitized logs and metrics show principal type, operation, request ID, status, and latency without token leakage. (open: the proxy `workload_auth_decision` event carries `principal_type`, `scope`, `request_id` and `outcome`, and `proxy_request_completed` carries `status_code`, but no latency field was found in `main.py`; token leakage scan is the B7 section) (the owner moved latency to a follow-up on 2026-12-14: `latency_ms` is implemented and tested in a pending proxy PR; production evidence is recorded after that PR is merged and deployed; it is not a closing requirement)

## Delivery order

1. [OP] Roadmap order 0 verification and the GCP identity inventory.
2. Approve the contract (intake review, then the Level L gates). Run alongside `IMP-042` (proxy, separate change).
3. Proxy B1 after `IMP-042` merges: empty policy (deny by default); production behavior does not change; run the B1 checks.
4. Reference documentation (no enforcement code under option (b)); then the runner (the PF endpoint gets `403` until enabled).
5. There is no non-production environment: pass the local negative matrix first.
6. Enable the allowlist in its own proxy PR; the owner operates it in a low-use window. Then one manual runner execution in production for that single principal, then one scheduled run, then observe retries and duplicates and run the B3 data check. Rollback is reverting that PR or shifting traffic to a named previous Cloud Run revision (record the revision and the exact command, and what the next merge does to pinned traffic: not yet verified, because the proxy deploys with `--set-env-vars`).
7. Attach sanitized evidence to the Issue. `IMP-045` and `IMP-046` start from the approved contract.

## Dependencies

- `IMP-021` (released) and `IMP-009` (released): their identity and OIDC controls are the baseline.
- `IMP-042` (proxy cache binding): must be merged before the implementation touches `_user_context`.
- `IMP-045` (`pf-sheets` workload) and `IMP-046` (global reference writes): consume this contract; designed together, implemented after it.
- `IMP-043` (gateway apply and rollback procedure): only if the route map ever has to change, which this item does not do.
- `IMP-036` and `IMP-048` follow in the proxy repository; do not run them in parallel with this work.
- `IMP-011` (Postman coverage) for the negative-case evidence.
- Local instructions: `pf-svc-gateway-proxy`, `pf-svc-reference`, `pf-postman`. `gcp-scheduler-runner` has none and is an external dependency.

## Rollback

Revert the allowlist-enabling PR (or shift to the named previous revision) and stop the scheduler invocation, keeping the authenticated perimeter. A manual environment edit is not a rollback: the next proxy deploy overwrites it. Never roll back by making `/reference/sync` public, by assigning the job to a human user, or by bringing back the retired `X-API-Key`.

## Change log

- 2026-12-12 revalidation: IMP-021 and IMP-009 are released, so they are no longer gates; the proxy always requires a user token (no `USER_CONTEXT_REQUIRED`); the route map leaves `/reference/*` unsecured at the gateway, so verification stays in the proxy; the runner is outside `modules/` with no `AGENTS.md`; no non-production environment exists, so the delivery order and rollout now use a deny-by-default deploy plus a local negative matrix; the API-key compatibility step was removed (retired); scope widened to cover `IMP-045` and `IMP-046`; the queue rank rule now follows the roadmap (order 1).
- 2026-12-12 intake review: Phase A (contract, order 1) and Phase B (implementation, order 3) under one ID; `IMP-029` is additive for users; reference enforcement is conditional (option (a) or (b)); the runner is an external dependency; the runner JSON key is a follow-up; rollback is repository-driven; added the B3 data check and the gateway-token negative test; `pf-sheets` docs moved to `IMP-045`.
- 2026-12-12 recommendation gates: product review and technical review APPROVED WITH CONDITIONS (recorded in the recommendation). Phase A may start now, in parallel with `IMP-042`. Conditions:
  - C1 (blocks all of Phase B): the contract section covers A1-A5 plus both Google issuer forms (the unverified issuer only routes the token to a verifier that then fully verifies it), identical responses for an unknown principal and a missing scope, fail-closed missing or invalid audience or policy that affects workloads only, no use of the user cache by the workload path, path matching on the exact forwarded string, option (a) limited to `/sync` and keeping income's direct reads working, a policy format that survives `deploy.yml` (`--set-env-vars` splits on commas), and a stated limit for the workload's `lookback_days`; it records the option (a) or (b) choice with an effort estimate and gets a light product check.
  - C2 (blocks the B1 proxy deploy; recorded 2026-12-12 in the change log below): record the current proxy revision (sanitized), the exact `update-traffic` rollback command, the restore command (`update-traffic --to-latest`), and the verified effect of a merge while traffic is pinned. The revert PR is the primary rollback; a revision shift is the emergency path only.
  - C3 (blocks B1): `IMP-042` is merged first.
  - C4 (blocks the reference step): validation row for `/sync` consistent with A3 (done above).
  - C5 (blocks the enabling PR): the [OP] inventory, runner branch protection, B1 evidence on the Issue, and the local matrix pass.
  - C6 (follow-up): B8 row (done above); the proxy does not use the shared reusable deploy workflow, so rollback reasoning follows its own `deploy.yml`; owner may ask for a permanent `--to-latest` guard in that file.
  - C7 (follow-up, at B2): record that the real runner token carries `email`, `email_verified`, and `sub`.
  - Follow-ups from the product owner: `IMP-045` and `IMP-046` cite the real contract heading once it exists (A2); explicit `USR_` count and denied-income/user rows (done above).
- 2026-12-12 Phase A draft: `contract.md` written by the design step (principals, scope catalog, verification rules, policy and its transport, `401`/`403` shapes, trusted context, reference options, runner outbound contract, `/sync` limits, rollback facts, doc changes). Status: draft until the owner decides O1-O6 (see `contract.md` section 11) and product review gives the light product check (C1). Findings that change the plan: the runner has no named runtime service account today (probably the default compute account, which must never be allowlisted; a dedicated one needs one narrow `actAs` grant, O3); the runner assumes an 1800 s retry budget although Cloud Scheduler allows 300 s per attempt and it retries `401`/`403`; design recommends reference option (b) because option (a) changes the shared deploy workflow and rests on an unverified Cloud Run behavior.

## Phase B steps (ordered; each is one implementation run unless noted)

Preconditions: C1 (contract approved), C2 (revision and rollback commands recorded), C3 (`IMP-042` merged), and the [OP] items in `contract.md` section 11.

1. Test step in `pf-svc-gateway-proxy`: the local negative matrix with a fake verifier seam (every `401`/`403` row, both issuer forms, a Google token only in `Authorization`, `HEAD`/`OPTIONS`, trailing slash, `//`, percent-encoded paths, caller-supplied `X-PF-*` dropped, workload on income and user routes, zero introspection calls, cache untouched, invalid or comma-mangled policy and audience, empty policy gives `403`, user path unchanged).
2. Implementation in `pf-svc-gateway-proxy` (B1): classification, verifier, policy module with empty grants, headers, logs, `deploy.yml` variables, proxy docs. The owner then deploys and runs the B1 checks. Rollback: revert the PR; emergency revision shift, then `--to-latest`.
3. `pf-svc-reference`: documentation-only PR under option (b) (in parallel with step 4 and 5); under option (a), a `pf-svc-common` step first, then reference code and tests.
4. `gcp-scheduler-runner` (after branch protection is confirmed and the dedicated service account exists): test step for config rejection, mint failure, no retry on `401`/`403`, `X-Request-ID` reuse, no token on non-PF endpoints, no redirects (the runner requires 100% coverage); then implementation for the typed `auth` block, `max_attempts`, the 300 s budget, `deploy.yml`, README. The first manual run must return `403`.
5. `pf-postman`: negative cases (in parallel with step 4).
6. `pf-base`: the root trusted-context rule.
7. `pf-svc-gateway-proxy` enabling PR (C5 satisfied): grants become `reference.sync`; the owner merges it in a low-use window; then B2 (manual run, scheduled run), B3 data counts, B6, and B8, with C7 claims taken from the logs.
- 2026-12-12 owner decisions on the contract (O1-O6): reference option (b); audience is a non-routed gateway path from a `GCP` variable; dedicated runner service account with one narrow `actAs` grant; Cloud Scheduler lowered to one retry after confirming the live value; the permanent proxy traffic check is a follow-up with `IMP-048`; `IMP-045` decides a separate stop scope. Phase B step 3 is documentation only in reference.
- 2026-12-12 Phase A light product check: product review APPROVED WITH CONDITIONS — contract covers A1-A5 and the C1 items; option (b) residual risk, the runner service-account actAs exception, and one scheduler retry accepted for a one-owner system; blocking before Phase B: (1) contract section 11 cleaned (done), (2) owner records the policy-transport decision (O7, pending); follow-ups: brief and plan wording aligned with O1/O3 (done), IMP-046 brief states option (b) and carries the run.invoker condition (done).
- 2026-12-12 O7 confirmed by the owner: the policy transport (reviewed module in the proxy repository, comma-free environment variables from the `GCP` variables) is final, so the product condition 2 is closed. Phase B now waits only on C2, C3 (`IMP-042`), and the [OP] inventory.
- 2026-12-12 C3 closed: `IMP-042` is merged (proxy PR #44, merge commit `899bed6`) and deployed (revision `pf-svc-gateway-proxy-00041-llv` serves 100%; authenticated gateway smoke `200`). The proxy's rollback floor for C2 moves from `00040-lcm` to `00041-llv` or later: rolling back to `00040-lcm` would silently undo `IMP-042`, and any Phase B rollback target must contain the `IMP-042` change. Phase B still waits on C2 (record the current revision and the commands), C4, C5, and the [OP] inventory.
- 2026-12-12 GCP inventory (read-only): see `contract.md` section 12. Corrections it forces: the runner already has a dedicated service account, so owner decision O3 (create one and grant `actAs`) is moot and the brief's "no new grant" holds; reference data was last refreshed on 2026-12-11 (the scheduler's last success was 2026-12-03), not stale since 2026-12-05; the reference `run.invoker` holders are only the proxy and income (the option (b) condition is met); the runner job has 3 retries (to be lowered to 1); the runner repository is public and unprotected (owner action before any runner change). Still open: the audience value and `GCP` variables, the database baseline counts for B3, and the post-deploy items.
- 2026-12-12 B3 baseline (read-only database counts, recorded in `contract.md` section 12): exchange rates, UF, UTM and IPC_CL are complete up to their publication dates; the income tax brackets for 2026-11 and 2026-12 are missing, and the sync skips years that already have brackets, so `/sync` alone will not fill them. Owner decision needed on how to close it (existing bracket refresh route now, or a `pf-svc-reference` completeness-check fix as a separate item). This is independent of the auth work and affects payroll for those two months.
- 2026-12-12 `GCP` variables created (owner asked the main session to do it): in the `pf-svc-gateway-proxy` repository, environment `GCP`, the variables `WORKLOAD_PRINCIPAL_SCHEDULER_RUNNER_EMAIL` (the runner's service account, not a personal address), `WORKLOAD_PRINCIPAL_SCHEDULER_RUNNER_SUBJECT` (its unique ID, validated as 21 digits) and `WORKLOAD_AUDIENCE` (owner decision O2: a non-routed path on the gateway host, which is only an agreed label the runner requests and the proxy checks). Values are not recorded here. Nothing reads them until the Phase B proxy change adds them to `deploy.yml`, so production behavior is unchanged. The runner will need the same audience as its own `PF_WORKLOAD_AUDIENCE` setting in Phase B.
- 2026-12-12 tax bracket gap closed: the owner ran the existing bracket refresh for 2026 (`200`, `upserted: 96`); a read-only check shows the 2026-11 and 2026-12 brackets now exist (96 rows over 12 months for 2025 and for 2026). The B3 baseline for brackets is therefore complete; the structural cause (the sync skips a year that already has any bracket row) remains and needs a separate `pf-svc-reference` item, which is not part of `IMP-029`.
- 2026-12-12 root cause of the bracket gap fixed (routine Level S change in `pf-svc-reference`, branch `fix/sync-complete-tax-brackets`, not yet committed or merged): `/sync` now refetches a bracket year unless every expected month is stored (all 12 for past years, months 1..today.month for the current year). Evidence: `make check` green (302 tests, 100% coverage), independent review READY after two rounds, technical review and product review light checks APPROVED. The manual refresh becomes only a fallback once it is deployed; add the PR link here when it exists. Non-blocking follow-ups, all for `pf-svc-reference` (one Level S change, or with `IMP-046` if it touches the same code; register only if a gap appears again): catch `TimeoutError` in the SII fetchers, log the months still missing after a sync, optionally check row counts per month.
- 2026-12-12 C2 recorded (rollback for the B1 proxy deploy; names only, read-only evidence): the proxy serves revision `pf-svc-gateway-proxy-00041-llv` at 100% on latest (`latestRevision: true`, not pinned); this is the rollback target for the B1 deploy and the floor from `IMP-042` (an older revision would undo it). Re-run the describe immediately before the B1 merge and update this line if the revision changed. Commands (project `coreassistant-474022`, region `us-central1`, the owner runs them): primary rollback is reverting the B1 PR; emergency shift: `gcloud run services update-traffic pf-svc-gateway-proxy --project=coreassistant-474022 --region=us-central1 --to-revisions=pf-svc-gateway-proxy-00041-llv=100`; restore after any shift, before or right after the next merge: `gcloud run services update-traffic pf-svc-gateway-proxy --project=coreassistant-474022 --region=us-central1 --to-latest`. Pinned-traffic trap: applies to the proxy only (its own `deploy.yml` keeps traffic on the latest revision; the shared workflow used by the other services moves traffic by name on each deploy); the effect of a merge while the proxy traffic is pinned is documented Cloud Run behavior (the new revision gets 0%) and was not tested in production, so after any shift run `--to-latest` and confirm 100% on the new revision before trusting a smoke test.
- 2026-12-12 Phase B step 1 done (tests first): test step added `tests/test_workload_auth.py` in `pf-svc-gateway-proxy` on branch `feat/imp-029-workload-auth-proxy` (122 tests, all red today: the `workload_policy` module does not exist; with a throwaway stub the suite showed 107 behavior failures and 15 user-path guards passing; the 47 existing tests pass untouched). Two B1-only default-policy tests must be flipped or removed in the separate enabling PR.
- 2026-12-12 B1 deployed and smoke-tested (names, status codes and lengths only): proxy PR #45 merged (merge commit `30b4bd0`); `CI / Validation` and `CI / Deploy to Cloud Run` succeeded; revision `pf-svc-gateway-proxy-00042-sbr` serves 100% on latest (`latestRevision: true`, not pinned); the rollback target is now `00042-sbr`'s predecessor `00041-llv` (the `IMP-042` floor). The five new environment variables reached the revision with values (lengths 56, 65, 21, 65, 63; no value recorded here); the deploy log has no warning from the screening loop (the only three annotations are old: the `uv` cache without a lockfile and the Node.js 20 deprecation). No error-level log event on the new revision. Smoke through the gateway: `GET /health` `200`; `GET /income/payroll` and `GET /reference/monetary-units` without a token `401`; `GET /income/payroll` with the owner's user token (Postman) `200` (about 26 s, a cold start, under the 60 s deadline), so the user path is unchanged. Still to check for B1: a real workload token returns `403` (the grants are empty) and carries `email`, `email_verified` and `sub` (condition C7); this needs a token minted for the runner service account.
- 2026-12-12 B1 live routing check (status codes and claim names only; no token or value recorded): impersonating the runner service account was denied for the owner's account (`serviceAccountTokenCreator` is not granted, and no grant was added), so the real runner token will be checked at the first manual runner run in Phase B (B2 and C7). Instead, a Google-issued ID token of the owner's own account (issuer `https://accounts.google.com`, claims `at_hash`, `aud`, `azp`, `email`, `email_verified`, `exp`, `iat`, `iss`, `sub`; segment lengths 102, 380 and 342, far under the 4096 and 8192 caps; its audience is not the workload audience) was sent through the gateway to `POST /reference/sync`: the response was `401 {"detail":"Invalid workload authentication."}`, while the same request with no token returned `401 {"detail":"Invalid user authentication."}` (the gateway's own token reaches the user path and is not classified as a workload). This verifies in production that API Gateway forwards the caller's `Authorization` in `X-Forwarded-Authorization` on the unsecured `/reference/*` routes (the contract section 3 assumption), that the proxy classifies a Google-issued token as a workload and verifies its signature and audience against Google's certificates, and that the gateway-token trap is closed. The workload token for the runner will be minted by the runner itself at Phase B; its `email`, `email_verified` and `sub` claims are the remaining C7 check.

## Status checkpoint (2026-12-12, end of session): where the work stopped and how to continue

Phase B steps 1-3 and the proxy B1 are done and deployed (proxy `00042-sbr`, user path unchanged). Step 4 (the runner) is **implemented locally but not committed, not reviewed to READY, and not deployed**. Nothing in production depends on the runner change yet.

**Done and merged or in review**
- Proxy B1: PR #45 merged and deployed; the deny-by-default workload path is live and verified (live routing check recorded above). The policy grants nothing, so every workload request is denied.
- Reference docs (step 3, option (b)): `pf-svc-reference` PR #42, open (docs and OpenAPI description only).
- Evidence and plan updates: `pf-improvements` PR #95, open.
- `GCP` environment variables exist in `pf-svc-gateway-proxy` (workload audience, runner service account email and unique ID) and in the runner repository (`PF_WORKLOAD_AUDIENCE`, `WORKLOAD_TOKEN_HOSTS`). Values are not recorded here.
- The active runtime's test guards were opened narrowly, on the owner's explicit order, for the runner's `test/` directory and its `.venv` test commands; the implementation guard was NOT opened, so the runner implementation was written by the main session.

**Runner work in `../gcp-scheduler-runner` (external repository, uncommitted; the owner decided runner changes go directly to `main` without protection)**
- Tests first (by the test step): 88 new tests in `test/helpers_workload_auth.py`, `test/http_executor/test_workload_auth_request_http_executor.py`, `test/http_executor/test_workload_auth_retry_http_executor.py`, `test/config/test_workload_auth_config.py`. They failed before the code; the 114 earlier tests stayed untouched.
- Implementation (main session): `src/models.py` (`auth`, `max_attempts`, `request_id`, `retryable`), `src/http_executor.py` (typed `auth`, a token minted per attempt from the metadata server, host allowlist, 401/403 permanent, per-endpoint `max_attempts`, 300 s budget, one `X-Request-ID` per execution), `.github/workflows/deploy.yml` (PF endpoint uses `auth`, no `X-API-Key`, `timeout` 270, `max_attempts` 1; the two new variables are required and the deploy FAILS if they are missing or unsafe, because an unset template variable makes the loader fail for every endpoint; `--max-retry-attempts` 3 to 1 in both the update and create paths, and the update path runs on every deploy), `README.md`, `.env.example`.
- Local validation of that state: 214 passed, coverage 100%, `black` and `isort` clean, `pylint` 10/10 on `src` and `test`; the workflow YAML parses; the variable check was exercised under `bash -e`; the generated `env-vars.yaml` was simulated.

**Independent review: CHANGES NEEDED, not yet resolved**
- **H1, High, confirmed by the main session with the real libraries:** the token host allowlist uses `urlsplit`, but `requests` and `urllib3` parse the URL differently, so `https://evil.example\@gateway.pf.example/reference/sync` passes the allowlist while the request goes to `evil.example`; a token valid for the proxy audience (about an hour, non-secret audience) would be sent to a third party. Reachable through `POST /execute` with caller-supplied `endpoints` or a tampered `ENDPOINTS`. **The current runner code must not be committed or deployed until this is fixed.**
- M1: non-dict `headers`, `headers: null`, a non-string `url` and similar inputs raise exceptions that escape `execute_single_endpoint` (a 500 for the whole run); regression against the old behavior.
- M2: endpoints that share a URL can swap their request ID and configuration on retry (retry pairing is by URL).
- M3: several validation branches have only line coverage and no assertions (invalid per-endpoint `max_attempts`, non-dict `auth`, port and backslash tricks, the exact 300 s boundary, request-ID alignment).
- Low: a metadata body with inner CR/LF could reach an exception message (L1); userinfo and non-443 ports on an allowed host are accepted (L2); the allowlist guard should also live in `execute_request` (L3); the deploy check should reject a comma in the audience, verify that the PF endpoint host is in `WORKLOAD_TOKEN_HOSTS`, and its comment is imprecise (L4); `.github/DEPLOYMENT.md` still shows `--max-retry-attempts=3` and the README omits invalid `max_attempts` and the `/execute` trust-boundary note (L6, L7).

**Interrupted step:** the test step was writing the failing tests for these findings when the usage limit cut it off (reset at 20:00 America/Santiago) and the owner then stopped it; it wrote no file, so the runner still has only the 214 tests above.

**How to continue (in order)**
1. Test step (hooks are open for the runner `test/` directory): write the failing tests for H1, L3, M1, M2, M3, L1 and L2, including a property test that goes through the real `requests` and `urllib3` parsers; suggested file `test/http_executor/test_workload_auth_review_http_executor.py`.
2. Fix `src/http_executor.py` and `src/models.py`: take the effective host from the parser `requests` uses; reject a backslash, userinfo, whitespace, control characters and a port other than 443 for `auth` endpoints; put the same guard in `execute_request`; make validation total (types first, never an exception escaping, `headers: null` behaves as before); carry each result's original position to pair retries by index instead of by URL; require the metadata body to look like a token (letters, digits and `._~+/=-`).
3. Fix `deploy.yml` (no comma in the audience, host of the PF endpoint must be in `WORKLOAD_TOKEN_HOSTS`, accurate comment), `.github/DEPLOYMENT.md`, README, then run `pytest` with 100% coverage, `black`, `isort`, `pylint` (all in `envtool.sh`) and ask independent review again until READY.
4. With the owner's authorization, commit directly to `main` of the runner. The deploy needs the owner's manual approval in GitHub (the `GCP` environment has required reviewers). Run one manual execution while the proxy policy is still empty: the PF endpoint must return `403` and the non-PF endpoint must stay `200`; the proxy log then shows the principal and closes C7.
5. Then the proxy enabling PR (grants become `reference.sync`, separate PR, low-use window, rollback by reverting it, or in an emergency shifting traffic to the proxy revision recorded right before that merge, which is `00042-sbr` today; re-run the `describe` first and record it), a manual run, the B3 data check, B8, and the full technical review and product review acceptance gates.

**Pending decisions or actions for the owner**
- Merge `pf-svc-reference` PR #42 and `pf-improvements` PR #95 (and this checkpoint, once committed).
- Approve the runner deploy in GitHub when it comes.
- Decide whether to delete the stale `ENDPOINTS` variable in the runner's `GCP` environment (the workflow does not use it).
- The root `AGENTS.md` and agent-runtime configuration have the owner's own uncommitted work; the guard edits made in this session sit inside it and should be reviewed before committing.


## Status update (2026-12-13): runner deployed, denial verified (C7)

- Runner commits on `main` of `gcp-scheduler-runner`: `8fa8fe0` (workload authentication) and `b398ff2` (pylint and mypy fixes). The first push failed the CI quality gate on lint only (nothing deployed); the second passed it. The owner approved the `GCP` deployment (run 49124646240); `deploy` and `setup-scheduler` succeeded.
- Review findings H1, M1, M2, M3, L1, L2, L3, L4, L6, L7 are fixed with tests (406 tests, 100% coverage). `pf-reviewer` returned READY with a limited read (it could not see the git diff or run tests); the later `execute_request` malformed-`auth` guard and the lint and type fixes were not re-reviewed.
- Manual run of the scheduler job at 15:05 UTC with the proxy policy still empty: the runner returned `500` (one endpoint failed, none had warnings), as designed. The proxy log shows `workload_auth_decision outcome=denied principal=scheduler-runner principal_type=workload reason_code=scope_not_granted` and `POST /reference/sync` `403`. This closes C7.
- Side effect to note: the job's retry count is 1, so Cloud Scheduler re-ran the whole list after the `500` about one minute later (a second denial, new request ID). The non-PF endpoint therefore ran twice. Once the proxy grants `reference.sync` the PF endpoint should return `200` and the job will no longer retry.
- Next: separate proxy PR granting `reference.sync` to the runner principal, a manual run, the B3 data check, B8, and the acceptance gates.

## Status update (2026-12-13, later): reference.sync granted, end-to-end run verified

- Proxy PR #46 (`pf-svc-gateway-proxy`, grants `reference.sync` to `scheduler-runner` only) was reviewed (`pf-reviewer` READY), passed its four required checks, was merged, and deployed as revision `pf-svc-gateway-proxy-00043-bvn` (100% traffic). Emergency rollback target: `00042-sbr`; normal rollback: revert PR #46.
- Manual run of the scheduler job at 15:28 UTC: the runner returned `200` once (no scheduler retry). The proxy logged `workload_auth_decision outcome=allowed principal=scheduler-runner principal_type=workload reason_code=granted scope=reference.sync service=reference` and `POST /reference/sync` `200`; `pf-svc-reference` handled `POST /sync` with the same request ID and returned `200`. The request ID propagated unchanged from proxy to backend.
- Not done yet: B3 data check (the content written by the sync was not inspected), B8, and the technical and product review acceptance gates.

## B3 data check after the run (2026-12-13, read-only `SELECT`s, counts and dates only)

- Missing dates after the 15:28 UTC run: none in any series. UF has every date from 2026-11-13 to 2026-12-31 (0 missing, 0 duplicated dates). USD and EUR end on 2026-12-11 (a Friday; 12 and 13 December are a weekend) with 250 and 249 rows in 365 days and 20 in 30 days. UTM ends 2026-12 and IPC_CL ends 2026-11 (12 rows each over 12 months). Income tax brackets for 2026: 96 rows (12 months), the last starting 2026-12-01, so the gap closed on 2026-12-12 is still closed.
- What this run wrote: 20 UF rows dated 2026-12-12 to 2026-12-31 carry `created_at` between 15:28:20 and 15:28:23 UTC (the window of the `POST /sync` request); no other series changed except one USD and one EUR row dated after the baseline. The baseline already listed UF through 2026-12-31, so those rows were most likely rewritten by an upsert that also sets `created_at`, not new dates; this was not confirmed in the `pf-svc-reference` code.
- Nothing was written by this check. B8 (rollback proof) and the two acceptance gates are still open.

## Evidence: B5, B6 (partial), B7 and the UF upsert (2026-12-13, read-only)

- **UF upsert confirmed in code:** `pf-svc-reference` `market_data_repository.py` writes exchange rates with `ON CONFLICT (currency_code, rate_date) DO UPDATE` and sets `value_clp`, `source` and `created_at = now()` on conflict (the comment says the refresh is deliberate). So the 20 UF rows with `created_at` at 15:28 UTC were rewritten rows, not new dates; this corrects the "most likely" wording in the B3 section above.
- **B5:** after the run, `USR_USER` 2, `USR_WORKSPACE` 0, `USR_WORKSPACE_MEMBER` 0, `USR_WORKSPACE_INVITATION` 0, `USR_IDENTITY_ACTION_OUTBOX` 2, `USR_REGISTRATION_ALLOWLIST` 2. The latest `created_at` and `updated_at` in `USR_USER` are 2026-12-12 02:57 UTC, before the 2026-12-13 15:28 UTC run, so the run created or changed no user row (counts only, no identities recorded).
- **B7:** the logs of the runner (35 entries), the proxy (96) and reference (115) for 2026-12-13 15:00 to 15:40 UTC contain no JWT-shaped string, no `Bearer` value and no `Authorization` header text (pattern scan; counts only).
- **B6:** not proven by values yet. The upsert is deterministic (same inputs give the same `value_clp` and `source`; only `created_at` changes), but a value comparison across two syncs will be taken during the B8 sequence.

## Evidence: runner follow-ups deployed, B8 and B6 (2026-12-13)

- **Runner follow-up `297591a`** (`pf-reviewer` READY; 411 tests, 100% coverage, `envtool.sh code-check --ci` clean): `auth.audience` must equal `PF_WORKLOAD_AUDIENCE` (fail closed when unset; also in `execute_request`); `gcloud run deploy` sets `--service-account` explicitly (the account the service already used); the Todoist endpoint has `"max_attempts": 1`. Deployed after the owner's approval (run 49129780930): revision `gcp-scheduler-runner-00039-9cb` at 100%, same runtime account, both workload variables set, both endpoints at `max_attempts` 1, scheduler job enabled with retry count 1.
- **B8 (emergency rollback path):** proxy traffic was moved from `00043-bvn` to `00042-sbr` (100%) with `gcloud run services update-traffic --to-revisions=pf-svc-gateway-proxy-00042-sbr=100`, then the job was run: `00042-sbr` returned `403` and logged `outcome=denied principal=scheduler-runner reason_code=scope_not_granted` (request_id `1d4d60b6-01ea-4c06-b4fd-c468f5b06506`); the runner returned `500`. About 15 s later traffic was restored with `gcloud run services update-traffic --to-latest` (100% on `00043-bvn`, which is latest). Cloud Scheduler's one retry (15:54:38 UTC) then reached `00043-bvn`: `outcome=allowed reason_code=granted scope=reference.sync` (request_id `2cc3dc60-cd84-469b-a7af-1cf7c46f495a`), reference `POST /sync` `200`, runner `200`. Pinned traffic after the test is back on latest. Revert of PR #46 as the primary rollback was not exercised (it would merge and deploy a new revision with empty grants); the emergency path is the one that had no proof.
- **B6:** an md5 over the ordered values of `REF_RATE_VALUE`, `REF_ECON_INDEX` and `REF_TAX_BRCKT` (14856, 167 and 1308 rows) was identical before and after the second sync (15:54 UTC): the second sync left every value and source unchanged (only `created_at` is rewritten by the upsert).
- Because Todoist now has `max_attempts` 1, the denied run re-ran the list once through the scheduler retry (one extra Todoist call).
- Still open: B2 (the scheduled 04:30 UTC run), B9 documentation (proxy `docs/operations.md`, `pf-postman`), the root `AGENTS.md` trusted-context rule, B4 evidence record, committing this plan and merging the pending PRs, and the owner's recording of the two acceptance gates.

## Evidence: B9 documentation PRs (2026-12-13)

- `pf-svc-gateway-proxy` PR #47: `docs/operations.md` timeout corrected to 300 s and the `X-API-Key` wording retired (it was retired by `IMP-021`; the proxy strips it). `pf-postman` PR #34: the collection description no longer says the gateway validates `X-API-Key`. `pf-base` PR #102: the shared trusted caller context rule in the root `AGENTS.md`. All three: required checks pass, strict docs check 0 findings; awaiting the owner's merge.
- **Deliberate deviation from contract section 10:** no `POST /reference/sync` negative-case requests were added to Postman, because `pf-postman`'s own invariant forbids requests whose only purpose is to demonstrate errors; those cases stay in automated tests (`pf-svc-gateway-proxy` `tests/test_workload_auth.py`) and in the reference API docs. The brief's B9 wording should be read accordingly (owner to confirm).
- A2 (the `IMP-045` and `IMP-046` briefs cite the contract) was already satisfied.

## Evidence: B9 merged, B4 and run.invoker check (2026-12-13)

- **Merged and deployed:** `pf-svc-gateway-proxy` #47, `pf-postman` #34 and `pf-base` #102 (all merged 16:02-16:03 UTC); `pf-svc-reference` #42 and `pf-improvements` #95 were already merged (2026-12-12). The proxy redeployed from #47 as revision `pf-svc-gateway-proxy-00044-4mx` at 100% traffic, with `WORKLOAD_AUDIENCE` and both runner principal variables still set; the `reference.sync` grant is unchanged.
- **B4:** `tests/test_workload_auth.py` in `pf-svc-gateway-proxy` at merge commit `4f0211d`: 209 passed. It includes `test_workload_token_on_income_and_user_routes_is_403` (a valid workload on income and user routes is denied) and asserts the captured user-introspection calls are empty on the workload path.
- **`run.invoker` holders (re-check at close):** `pf-svc-reference`: only the proxy and income service accounts (the option (b) condition still holds). `pf-svc-income`: the proxy and the income deployer. `pf-svc-user`: the proxy and the user deployer. `pf-svc-gateway-proxy`: the API Gateway accounts and the proxy account. `gcp-scheduler-runner`: only the scheduler OIDC account. No human or `allUsers` binding on any of them. (Names only, no emails.)
- **Still open:** B2 (the 04:30 UTC scheduled run), the owner's recording of the two acceptance gates, the stale runner `ENDPOINTS` variable decision, the tax-bracket sync follow-up Issue, and committing the plan updates in `pf-improvements`.

## Change log (alignment)

- 2026-12-13 alignment: the status line and the checklists (contract and policy design, implementation, validation matrix) were aligned with the evidence already recorded in this file; no new evidence was added, and rows without recorded evidence stay unchecked. After independent review, the user-token `/sync` row was reopened and the `X-PF-User-*` row was checked as inferred. A second review reopened or annotated the rows that rested only on inference; see the notes on each row.

## Findings and next steps (2026-12-13)

### Findings

- The Cloud Scheduler job retry count is 1, so any non-2xx run executes the whole endpoint list twice, Todoist included. Observed on the denied runs (status update 2026-12-13 and the B8 section).
- The sync upsert rewrites `created_at` on existing UF rows; values and sources are unchanged (B3 and B6 sections).
- Reference enforces nothing under option (b); the boundary is Cloud Run IAM, and the residual risk is owned by `IMP-046`. The `run.invoker` holders were recorded on 2026-12-13; the re-check at close is pending.
- Rollback: the emergency revision path was proven (B8). The primary path (reverting PR #46) was not exercised. The pinned-traffic effect of a merge is documented Cloud Run behavior but untested in production.
- The `pf-reviewer` read of the runner work was limited (no git diff or test run); the later `297591a` follow-up got READY.
- The runner repository `main` has no branch protection (accepted risk, owner decision 2026-12-12); the deploy JSON key is tracked by `IMP-025`.
- The Postman negative-case deviation (B9) awaits owner confirmation.
- The user-token check on `/reference/sync` was recorded only on an income route; the validation row was reopened in the 2026-12-13 alignment.
- Open owner decisions: the stale runner `ENDPOINTS` variable and the tax-bracket follow-up Issue.
- The `pf-svc-reference` tax-bracket fix (branch `fix/sync-complete-tax-brackets`) is merged as PR #41 (merge commit `2fddb91`, verified with `git log` on the checkout). The follow-up Issue for the non-blocking items is an open owner decision (line 137 says to register it only if a gap appears again).

### Next steps (in order)

1. B2: observe the scheduled run of 2026-12-14 04:30 UTC (expect `200` with no scheduler retry; proxy log `outcome=allowed reason_code=granted scope=reference.sync`); record sanitized evidence.
2. Re-check the `run.invoker` holders at close (names only).
3. Draft the two acceptance gates for the owner to record (technical review first, then product review). The owner records the verdicts.
4. Owner decisions: the stale `ENDPOINTS` variable; the tax-bracket follow-up Issue; confirm the B9 Postman deviation.
5. Merge the pending `pf-improvements` change(s), then update the roadmap and the Project together once the item is accepted.
6. Start `IMP-045` and `IMP-046` from the approved contract; `IMP-025` must close before the user allowlist widens.

## Status update (2026-12-14): where the work stands

**Done (evidence in the sections above)**

- Proxy workload path live and verified: B1 (PR #45), `reference.sync` grant (PR #46), docs PRs (proxy #47, postman #34, base #102) merged; the proxy serves revision `pf-svc-gateway-proxy-00044-4mx` at 100% traffic.
- Runner deployed (`8fa8fe0`, `b398ff2`, `297591a`); C7 closed; end-to-end run, B3, B4, B5, B6, B7 and B8 (emergency rollback path) recorded; `run.invoker` holders recorded on 2026-12-13.
- `pf-svc-reference` PRs #41 (bracket sync fix) and #42 (docs) and `pf-improvements` PRs #95 and #100 are merged.

**Pending**

1. B2: observe the scheduled run of 2026-12-14 04:30 UTC (expect `200`, no scheduler retry, proxy log `outcome=allowed reason_code=granted scope=reference.sync`). No evidence is recorded yet: the agents have no cloud access, so the evidence script `scripts/imp-029-gcp-02.sh` (read-only, git-ignored runtime script in the ecosystem root, rule `/scripts/imp-*.sh`) was prepared for the owner to run in Cloud Shell; its archive has not been returned yet.
2. Re-check the `run.invoker` holders at close (same script, names only).
3. Acceptance gates, in order: technical review, then product review; each needs the B2 and `run.invoker` evidence first. The owner records the verdicts; the earlier gate reviews returned ACCEPT WITH CONDITIONS.
4. Owner decisions: delete or keep the stale runner `ENDPOINTS` variable; open or not the follow-up Issue for the non-blocking bracket items (the plan says only if a gap appears again); confirm the B9 Postman deviation (no negative-case requests, per the `pf-postman` invariant).
5. Merge any remaining `pf-improvements` change, then update the roadmap and the Project together once the item is accepted.
6. Start `IMP-045` and `IMP-046` from the approved contract; `IMP-025` must close before the user allowlist widens.

**Process note:** the pending `.gitignore` rule in `pf-base` (uncommitted, needs its own PR if kept) exists only to keep runtime scripts out of git. Agent cloud access (a dedicated read-only role for GCP and Neon, and moving git writes out of `pf-coder`) is under discussion and is not part of IMP-029; if the owner wants it, it goes through intake as its own improvement.

## Evidence: B2 scheduled run and run.invoker re-check (2026-12-14, read-only)

Collected by running `scripts/imp-029-gcp-02.sh` (read-only, no mutations, names only) with the owner's local `gcloud` session, on the owner's instruction, at 2026-12-14T18:49Z. Window 04:20 to 04:50 UTC.

- B2 passed: the scheduler job had one `AttemptStarted` and no retry. Runner `POST /execute` returned 200 (revision `gcp-scheduler-runner-00040-vqc`, newer than the 00039-9cb recorded earlier), proxy `POST /reference/sync` returned 200 (`pf-svc-gateway-proxy-00044-4mx`, 100% traffic), reference `POST /sync` returned 200.
- Proxy log: `outcome=allowed principal=scheduler-runner principal_type=workload reason_code=granted scope=reference.sync service=reference`, request ID `1f07546f-e5fa-4a34-9fdb-a6d8cce6f005`.
- `run.invoker` re-check: reference = proxy and income; income = proxy and income deployer; user = proxy and user deployer; proxy = API Gateway accounts, proxy, one Google service agent; runner = `gcp-scheduler-oidc`. No `allUsers`, `allAuthenticatedUsers` or `user:` member. The option (b) condition holds.
- Still open: the owner's recording of the two acceptance gates and the owner decisions listed above.

## Local changes pending commit (2026-12-14)

- `pf-svc-gateway-proxy`: `proxy_request_completed` now logs `latency_ms`; test `test_proxy_request_completed_logs_latency` (210 tests pass). Closes the latency row once merged and deployed.
- `pf-svc-reference`: `test_principal_headers_are_ignored` shows `X-PF-Principal*` and `X-PF-Scope` do not change the response (unit tests pass; the integration suite needs a local PostgreSQL and was not run). Closes the reference-ignores-headers row once merged.
- `pf-svc-gateway-proxy`: `test_missing_audience_does_not_affect_users` added; the proxy suite on the current tree is 258 passed, 2 skipped (supersedes the 210 above). The user-token check on `/reference/sync` is covered by the existing `test_user_sync_still_carries_user_headers_only` (coverage by test, not a production run).
- Technical gate (2026-12-14, `pf-tech-lead`): ACCEPT WITH CONDITIONS. Blocking before close: (1) merge the proxy and reference PRs with green checks and record them; (2) record one production `proxy_request_completed` line with `latency_ms` after deploy, or move the latency row to a named follow-up; (3) record the runner's second review round (PRs #15 and #16, commits `63703dc`, `485cac0`, `c37abe7`, findings M1 to M4, deploy and approval for revision `00040-vqc`, and whether `pf-security-reviewer` ran); (4) fix stale lines. Follow-ups: identify the Google service agent that now holds `run.invoker` on the proxy; the reference test covers `GET /exchange-rates` only; document that `latency_ms` is the backend round trip only.
- Not done: the owner decisions, the product gate and the recording of both gates.

## Evidence: runner second review round (2026-12-14, reconstructed from git and a read-only review)

- Runner `main`: PR #15 (`63703dc`, merge `dee5fbc`, tests written first: 178 failed and 102 passed when added) and PR #16 (`485cac0`, merge `c37abe7`), merged on 2026-12-13 at 23:14 and 23:38 -03. The commit message states 709 tests and 100% coverage; this was not re-run here.
- Findings of that round (labels differ from the earlier M1 to M3): M1 header allowlist when `auth` is set (Content-Type and Accept only); M2 total endpoint validation, no escaping exceptions; M3 no configured value in errors, output or logs; M4 no `auth` block or payload for caller-supplied endpoints. Their severities are not recorded in the commits.
- `pf-security-reviewer` on `git diff 297591a..HEAD` (read-only, no tests run): **CLEAR**, no Critical, High or Medium. The host allowlist uses the same parser pair `requests` uses (the earlier H1 class holds), no token leakage found, redirects off, 401 and 403 not retried, fail-closed on every mint or configuration error.
- Low observations, none blocking: (1) `GET /execute` builds the executor with `allow_auth=True` by default, safe today because endpoints come only from configuration, but the default is the permissive direction; (2) a 3xx from an `auth` endpoint is retryable and re-mints a token to the same allowed host; (3) a whitespace-only `PF_WORKLOAD_AUDIENCE` counts as configured, though the mint then fails closed. Inferred, not proven: `requests` with `trust_env` could read `.netrc` or proxy variables; `trust_env=False` would remove the question.
- Not verified here: the deploy run that produced revision `gcp-scheduler-runner-00040-vqc` and the owner's approval of that deploy (the owner confirms), the pinned `requests` and `urllib3` versions, and real network egress.

## Product gate (2026-12-14, `pf-product-owner`, advisory; the owner records the approval)

Verdict: ACCEPT WITH CONDITIONS. Criteria A1 to A5, B2, B3, B5 and B6 met; B4 met by test (no non-production environment); B1 met with the `/reference/sync` user-token check covered by test only; B7 met for 2026-12-13 (no scan of runner revision `00040-vqc` yet); B8 met on the emergency path; B9 met with a deviation (no Postman negative cases, per the `pf-postman` invariant). No in-scope item is unmet; recurring cost stays about zero.

Conditions: (1) proxy and reference PRs merged with green checks and recorded; (2) latency row evidenced in production or moved to a named follow-up (acceptable, latency is not a brief criterion); (3) the owner confirms the deploy and approval of runner revision `00040-vqc` and the deploy run ID is recorded; (4) stale plan lines fixed (line 7 and the closed rows); (5) the owner accepts the B9 Postman deviation and the brief's B9 wording is amended; (6) the Google service agent holding `run.invoker` on the proxy is identified or named as a follow-up.

Non-blocking follow-ups: the `ENDPOINTS` variable, the bracket Issue, the three Low security observations and `trust_env`, the reference test scope, the `latency_ms` documentation note, a B7 scan for `00040-vqc`, IMP-025, then IMP-045 and IMP-046.

## Owner decisions and approval (2026-12-14)

On the owner's instruction in the session: (1) both gates (technical and product, ACCEPT WITH CONDITIONS) are approved, with their open conditions kept in this record; (2) the Postman deviation of B9 is accepted and the brief's B9 is amended; (3) latency moves to a follow-up, not a closing requirement; (4) commits and pull requests for the proxy, reference and improvements changes are authorized. Still open for the owner: the deploy run ID and approval of runner revision `00040-vqc`, the `ENDPOINTS` variable of the `GCP` environment, and the bracket follow-up Issue (recommendation: do not open).

## Merge and deploy record (2026-12-14, after the owner merged and deployed)

- Merged: `pf-svc-gateway-proxy` PR #48 (`9ae968e`, `latency_ms` and the missing-audience test), `pf-svc-reference` PR #43 (`e67cbe6`, `X-PF-Principal*` ignored), `pf-improvements` PR #103 (`36e7d14`). The owner reports the repositories are deployed. The proxy serves revision `pf-svc-gateway-proxy-00045-vxz` at 100% traffic (read-only `gcloud`).
- Latency: a search of the last two days found no `proxy_request_completed` line with `latency_ms` yet, because no request has reached the new revision. The next scheduled run (04:30 UTC) should produce one; record it here as a sanitized line. The row stays a follow-up, not a closing requirement.
- Runner `ENDPOINTS` variable of the `GCP` GitHub environment: deleted by the owner's conditional instruction. `deploy.yml` defines `ENDPOINTS` in its own `env:` block and nothing reads `vars.ENDPOINTS`; the remaining variables are `EMAIL_ADDRESS`, `PF_WORKLOAD_AUDIENCE`, `REQUEST_TIMEOUT` and `WORKLOAD_TOKEN_HOSTS`.
- Runner revision `gcp-scheduler-runner-00040-vqc`: created at 2026-12-14T02:41:33Z by workflow run `49199790440` ("Deploy to Cloud Run", commit `c37abe7`, merge of runner PR #16; jobs `quality-gate`, `deploy` and `setup-scheduler` all succeeded). GitHub records the approval of the `GCP` environment for that run as `approved` by the repository owner (`mrturo`). This closes technical-gate condition 3 and product-gate condition 3, apart from the severities of M1 to M4, which the commits do not record.
- Still open for the owner: the decision on the bracket follow-up Issue (recommendation: do not open). Then update the roadmap and the Project together.

## Final summary (2026-12-14)

- **Shipped:** scheduler workload authentication end to end. The runner mints a Google OIDC token only for configured PF endpoints (runner revision `00040-vqc`); the proxy verifies it against a deny-by-default policy and grants only `reference.sync` to `scheduler-runner` (proxy revision `00045-vxz`); the scheduled sync of 2026-12-14 04:30 UTC returned 200 with no retry. Both acceptance gates returned ACCEPT WITH CONDITIONS and the owner approved them.
- **Not shipped:** Postman negative cases (accepted deviation), a production `latency_ms` line (follow-up), the primary rollback path was never exercised (the emergency path was).
- **Authoritative artifacts:** `contract.md` for principals and scopes, `plan.md` for evidence, the `pf-svc-reference` and proxy `docs/`.
- **Follow-ups:** `latency_ms` production line after the next scheduled run; identify the Google service agent holding `run.invoker` on the proxy; the three Low runner observations and `trust_env`; severities of the second-round runner findings; bracket follow-up Issue only if a gap reappears; `IMP-025` before the user allowlist widens; then `IMP-045` and `IMP-046`.

