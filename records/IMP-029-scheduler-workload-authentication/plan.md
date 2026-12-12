# Plan: scheduler workload authentication

Date: 2026-12-05

Revalidated: 2026-12-12 (against the code and the roadmap; see the change log)

Status: implementation pending; the brief and the recommendation were approved by the owner on 2026-12-12 (with the product and technical conditions); Phase A (contract) is in review, Phase B is blocked until its conditions are met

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
- [ ] [OP] Roadmap order 0: last successful reference sync and the `pf-sheets` Apps Script logs, before anything is enabled.
- [ ] Optional: record sanitized evidence of the current failing call. The proxy now answers `401 "User authentication required."` when no token is present and `"Invalid user authentication."` for a malformed or non-user token, so the 2026-12-05 message does not identify the case by itself.
- [x] Owner decisions recorded in the brief (2026-12-12): reference option (b) (decided after the contract design); the runner is an external dependency listed in the root repository map with minimal rules; the runner JSON deploy key is a follow-up (`IMP-025`); the owner operates the rollback in a low-use window; no route-map change.
- [x] [OP] Before enabling: runner service account, `run.invoker` holders, and the reference timeout recorded, sanitized, in `contract.md` section 12 (holders on reference are only the proxy and income accounts, which satisfies option (b)).
- [x] Before any runner change: the runner repository (`mrturo/gcp-scheduler-runner`, public) has **no branch protection on `main`** (checked 2026-12-12). Owner decision (2026-12-12): the risk is accepted; no required checks are enabled, and runner changes are merged directly to `main`. This is an explicit exception to the shared protected-`main` workflow, because the runner is an external dependency (root `AGENTS.md`); the runner's tests and its 100% coverage gate still run locally before each change.

## Contract and policy design (no code; one contract for `IMP-029`, `IMP-045`, `IMP-046`)

- [ ] Add the contract section to this record (brief A1-A5). Define the principal model: principal types (user, workload), the workload identity (service-account email), the audience, and a scope per operation (at least `reference.sync`, `reference.export`, `reference.write`). `IMP-045` and `IMP-046` consume it; they must not choose their own.
- [ ] Define how the proxy verifies a workload token (Google issuer, audience, expiry, `email_verified`, service-account email against an explicit allowlist) and where it reads it (`X-Forwarded-Authorization`, then `Authorization`, as today). The classification happens in `forward` before `_user_context`, and the two paths are mutually exclusive.
- [ ] Define the trusted proxy-to-reference system-principal header/context; the proxy never forwards caller-supplied equivalents. Reference option (b) is decided: the IAM-only boundary is recorded as residual risk and enforcement moves to `IMP-046`; a header-presence check is never allowed.
- [ ] State that `IMP-029` is additive for users: `/sync` stays reachable by an ACTIVE user until `IMP-046`.
- [ ] Fix the verification rules: classification by issuer, `verify_oauth2_token` with a dedicated audience distinct from every Cloud Run URL, `email_verified`, allowlist by email and unique ID, gateway service account excluded, exact method/path matching, `401` versus `403` shapes.
- [ ] Set the runner `/sync` timeout from a measured or estimated worst case, at or below the 300 s gateway deadline.
- [ ] Define the operation policy schema: environment-specific, explicit, deny by default, with the exact route allowlist (`reference.sync` first) and an explicit denial of income, user, and workspace routes.
- [ ] Define the runner's typed outbound OIDC configuration (audience, token source, timeout, `Authorization` conflict rule, token only for configured PF endpoints, no retry on `401`/`403`). Add the runner to the root `AGENTS.md` repository map as an external dependency with these minimal rules (a `pf-base` change).
- [ ] Update the `pf-svc-reference` `docs/api.md`, the proxy docs, and the `pf-postman` contract according to each repository's local rules. The `pf-sheets` documentation belongs to `IMP-045`.

## Implementation (after the design is approved and `IMP-042` is merged)

Proxy first, then reference, then the runner, as in the roadmap.

- [ ] Proxy (B1): workload-principal classification and fail-closed authorization before `_user_context`, with an empty policy; the user path, introspection, cache, trusted user headers, and cross-user denial stay unchanged. New principal headers stay out of the forwarded-header list, with a test. Deploy and run the B1 checks.
- [ ] Reference (option (b), documentation only): state the workload path and the residual risk in `docs/api.md` and fix it on `lookback_days`; no enforcement code.
- [ ] Runner: short-lived OIDC token acquisition per request for the dedicated audience, only for configured PF endpoints; never persisted, never in logs, results, or email; remove the retired `X-API-Key` setting on the sync endpoint; update the runner README (B9).
- [ ] Proxy (enabling step, after the runner is deployed): a separate PR that enables the `reference.sync` allowlist.
- [ ] The runner account gets no IAM grant (it mints its own token); its deployer gets one narrow `actAs` on that account (owner decision). No database-owner or shared identities.
- [ ] Add a test seam: a local fake token verifier so the negative matrix runs without a non-production environment.

## Validation matrix

- [ ] Runner: valid audience token acquisition and outbound request.
- [ ] Runner: missing ADC, token-mint failure, timeout, and malformed endpoint configuration fail safely.
- [ ] Proxy: missing, malformed, expired, wrong-audience, wrong-issuer, unknown-principal, and insufficient-scope tokens are rejected.
- [ ] Proxy: a valid scheduler principal can invoke only the allowlisted operation.
- [ ] Proxy: a valid user token still follows user introspection and still reaches `/sync` (no workload-only routes exist in this item; `IMP-046` changes that).
- [ ] Proxy: a request with no caller token, carrying only the gateway's own Google token in `Authorization`, is `401`; path-normalization bypasses are denied.
- [ ] Proxy: introspection call count is asserted as zero on the workload path.
- [ ] Proxy: a valid workload calling an income or user route is denied (B4).
- [ ] Workload requests leave the `USR_` record count unchanged before and after the run (B5).
- [ ] Proxy: workload requests never emit `X-PF-User-ID`, `X-PF-User-Status`, or call user introspection; a caller-supplied equivalent is dropped.
- [ ] Reference (option (b)): income's direct reads from reference keep working and reference ignores the `X-PF-Principal*` headers.
- [ ] Rollback proof (B8): reverting the enabling PR or shifting to the named revision denies the next workload call, and re-enabling restores it.
- [ ] A missing or malformed `WORKLOAD_AUDIENCE` or policy (including a policy mangled by comma splitting in `--set-env-vars`) denies workloads, does not fail at startup, and leaves the user path working.
- [ ] Both Google issuer forms are accepted, an unknown issuer is `401`, and an unknown principal and an allowlisted principal without the scope get the same response.
- [ ] The workload path never reads or writes `_user_context_cache`, and policy matching uses the exact forwarded path string.
- [ ] Repeated sync calls are safe and observable (retries, duplicates).
- [ ] B3 data check: sanitized count of missing dates per series from the last successful sync (order 0) to today, before and after the run.
- [ ] Postman and integration tests cover positive and negative cases without committed credentials.
- [ ] Sanitized logs and metrics show principal type, operation, request ID, status, and latency without token leakage.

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
- 2026-12-12 recommendation gates: `pf-product-owner` and `pf-tech-lead` APPROVED WITH CONDITIONS (recorded in the recommendation). Phase A may start now, in parallel with `IMP-042`. Conditions:
  - C1 (blocks all of Phase B): the contract section covers A1-A5 plus both Google issuer forms (the unverified issuer only routes the token to a verifier that then fully verifies it), identical responses for an unknown principal and a missing scope, fail-closed missing or invalid audience or policy that affects workloads only, no use of the user cache by the workload path, path matching on the exact forwarded string, option (a) limited to `/sync` and keeping income's direct reads working, a policy format that survives `deploy.yml` (`--set-env-vars` splits on commas), and a stated limit for the workload's `lookback_days`; it records the option (a) or (b) choice with an effort estimate and gets a light product check.
  - C2 (blocks the B1 proxy deploy; recorded 2026-12-12 in the change log below): record the current proxy revision (sanitized), the exact `update-traffic` rollback command, the restore command (`update-traffic --to-latest`), and the verified effect of a merge while traffic is pinned. The revert PR is the primary rollback; a revision shift is the emergency path only.
  - C3 (blocks B1): `IMP-042` is merged first.
  - C4 (blocks the reference step): validation row for `/sync` consistent with A3 (done above).
  - C5 (blocks the enabling PR): the [OP] inventory, runner branch protection, B1 evidence on the Issue, and the local matrix pass.
  - C6 (follow-up): B8 row (done above); the proxy does not use the shared reusable deploy workflow, so rollback reasoning follows its own `deploy.yml`; owner may ask `pf-thinker` for a permanent `--to-latest` guard in that file.
  - C7 (follow-up, at B2): record that the real runner token carries `email`, `email_verified`, and `sub`.
  - Follow-ups from the product owner: `IMP-045` and `IMP-046` cite the real contract heading once it exists (A2); explicit `USR_` count and denied-income/user rows (done above).
- 2026-12-12 Phase A draft: `contract.md` written by `pf-thinker` (principals, scope catalog, verification rules, policy and its transport, `401`/`403` shapes, trusted context, reference options, runner outbound contract, `/sync` limits, rollback facts, doc changes). Status: draft until the owner decides O1-O6 (see `contract.md` section 11) and `pf-product-owner` gives the light product check (C1). Findings that change the plan: the runner has no named runtime service account today (probably the default compute account, which must never be allowlisted; a dedicated one needs one narrow `actAs` grant, O3); the runner assumes an 1800 s retry budget although Cloud Scheduler allows 300 s per attempt and it retries `401`/`403`; `pf-thinker` recommends reference option (b) because option (a) changes the shared deploy workflow and rests on an unverified Cloud Run behavior.

## Phase B steps (ordered; each is one `pf-coder` run unless noted)

Preconditions: C1 (contract approved), C2 (revision and rollback commands recorded), C3 (`IMP-042` merged), and the [OP] items in `contract.md` section 11.

1. `pf-tester` in `pf-svc-gateway-proxy`: the local negative matrix with a fake verifier seam (every `401`/`403` row, both issuer forms, a Google token only in `Authorization`, `HEAD`/`OPTIONS`, trailing slash, `//`, percent-encoded paths, caller-supplied `X-PF-*` dropped, workload on income and user routes, zero introspection calls, cache untouched, invalid or comma-mangled policy and audience, empty policy gives `403`, user path unchanged).
2. `pf-coder` in `pf-svc-gateway-proxy` (B1): classification, verifier, policy module with empty grants, headers, logs, `deploy.yml` variables, proxy docs. The owner then deploys and runs the B1 checks. Rollback: revert the PR; emergency revision shift, then `--to-latest`.
3. `pf-svc-reference`: documentation-only PR under option (b) (in parallel with step 4 and 5); under option (a), a `pf-svc-common` step first, then reference code and tests.
4. `gcp-scheduler-runner` (after branch protection is confirmed and the dedicated service account exists): `pf-tester` for config rejection, mint failure, no retry on `401`/`403`, `X-Request-ID` reuse, no token on non-PF endpoints, no redirects (the runner requires 100% coverage); then `pf-coder` for the typed `auth` block, `max_attempts`, the 300 s budget, `deploy.yml`, README. The first manual run must return `403`.
5. `pf-postman`: negative cases (in parallel with step 4).
6. `pf-base`: the root trusted-context rule.
7. `pf-svc-gateway-proxy` enabling PR (C5 satisfied): grants become `reference.sync`; the owner merges it in a low-use window; then B2 (manual run, scheduled run), B3 data counts, B6, and B8, with C7 claims taken from the logs.
- 2026-12-12 owner decisions on the contract (O1-O6): reference option (b); audience is a non-routed gateway path from a `GCP` variable; dedicated runner service account with one narrow `actAs` grant; Cloud Scheduler lowered to one retry after confirming the live value; the permanent proxy traffic check is a follow-up with `IMP-048`; `IMP-045` decides a separate stop scope. Phase B step 3 is documentation only in reference.
- 2026-12-12 Phase A light product check: pf-product-owner APPROVED WITH CONDITIONS — contract covers A1-A5 and the C1 items; option (b) residual risk, the runner service-account actAs exception, and one scheduler retry accepted for a one-owner system; blocking before Phase B: (1) contract section 11 cleaned (done), (2) owner records the policy-transport decision (O7, pending); follow-ups: brief and plan wording aligned with O1/O3 (done), IMP-046 brief states option (b) and carries the run.invoker condition (done).
- 2026-12-12 O7 confirmed by the owner: the policy transport (reviewed module in the proxy repository, comma-free environment variables from the `GCP` variables) is final, so the product condition 2 is closed. Phase B now waits only on C2, C3 (`IMP-042`), and the [OP] inventory.
- 2026-12-12 C3 closed: `IMP-042` is merged (proxy PR #44, merge commit `899bed6`) and deployed (revision `pf-svc-gateway-proxy-00041-llv` serves 100%; authenticated gateway smoke `200`). The proxy's rollback floor for C2 moves from `00040-lcm` to `00041-llv` or later: rolling back to `00040-lcm` would silently undo `IMP-042`, and any Phase B rollback target must contain the `IMP-042` change. Phase B still waits on C2 (record the current revision and the commands), C4, C5, and the [OP] inventory.
- 2026-12-12 GCP inventory (read-only): see `contract.md` section 12. Corrections it forces: the runner already has a dedicated service account, so owner decision O3 (create one and grant `actAs`) is moot and the brief's "no new grant" holds; reference data was last refreshed on 2026-12-11 (the scheduler's last success was 2026-12-03), not stale since 2026-12-05; the reference `run.invoker` holders are only the proxy and income (the option (b) condition is met); the runner job has 3 retries (to be lowered to 1); the runner repository is public and unprotected (owner action before any runner change). Still open: the audience value and `GCP` variables, the database baseline counts for B3, and the post-deploy items.
- 2026-12-12 B3 baseline (read-only database counts, recorded in `contract.md` section 12): exchange rates, UF, UTM and IPC_CL are complete up to their publication dates; the income tax brackets for 2026-11 and 2026-12 are missing, and the sync skips years that already have brackets, so `/sync` alone will not fill them. Owner decision needed on how to close it (existing bracket refresh route now, or a `pf-svc-reference` completeness-check fix as a separate item). This is independent of the auth work and affects payroll for those two months.
- 2026-12-12 `GCP` variables created (owner asked the main session to do it): in the `pf-svc-gateway-proxy` repository, environment `GCP`, the variables `WORKLOAD_PRINCIPAL_SCHEDULER_RUNNER_EMAIL` (the runner's service account, not a personal address), `WORKLOAD_PRINCIPAL_SCHEDULER_RUNNER_SUBJECT` (its unique ID, validated as 21 digits) and `WORKLOAD_AUDIENCE` (owner decision O2: a non-routed path on the gateway host, which is only an agreed label the runner requests and the proxy checks). Values are not recorded here. Nothing reads them until the Phase B proxy change adds them to `deploy.yml`, so production behavior is unchanged. The runner will need the same audience as its own `PF_WORKLOAD_AUDIENCE` setting in Phase B.
- 2026-12-12 tax bracket gap closed: the owner ran the existing bracket refresh for 2026 (`200`, `upserted: 96`); a read-only check shows the 2026-11 and 2026-12 brackets now exist (96 rows over 12 months for 2025 and for 2026). The B3 baseline for brackets is therefore complete; the structural cause (the sync skips a year that already has any bracket row) remains and needs a separate `pf-svc-reference` item, which is not part of `IMP-029`.
- 2026-12-12 root cause of the bracket gap fixed (routine Level S change in `pf-svc-reference`, branch `fix/sync-complete-tax-brackets`, not yet committed or merged): `/sync` now refetches a bracket year unless every expected month is stored (all 12 for past years, months 1..today.month for the current year). Evidence: `make check` green (302 tests, 100% coverage), `pf-reviewer` READY after two rounds, `pf-tech-lead` and `pf-product-owner` light checks APPROVED. The manual refresh becomes only a fallback once it is deployed; add the PR link here when it exists. Non-blocking follow-ups, all for `pf-svc-reference` (one Level S change, or with `IMP-046` if it touches the same code; register only if a gap appears again): catch `TimeoutError` in the SII fetchers, log the months still missing after a sync, optionally check row counts per month.
- 2026-12-12 C2 recorded (rollback for the B1 proxy deploy; names only, read-only evidence): the proxy serves revision `pf-svc-gateway-proxy-00041-llv` at 100% on latest (`latestRevision: true`, not pinned); this is the rollback target for the B1 deploy and the floor from `IMP-042` (an older revision would undo it). Re-run the describe immediately before the B1 merge and update this line if the revision changed. Commands (project `coreassistant-474022`, region `us-central1`, the owner runs them): primary rollback is reverting the B1 PR; emergency shift: `gcloud run services update-traffic pf-svc-gateway-proxy --project=coreassistant-474022 --region=us-central1 --to-revisions=pf-svc-gateway-proxy-00041-llv=100`; restore after any shift, before or right after the next merge: `gcloud run services update-traffic pf-svc-gateway-proxy --project=coreassistant-474022 --region=us-central1 --to-latest`. Pinned-traffic trap: applies to the proxy only (its own `deploy.yml` keeps traffic on the latest revision; the shared workflow used by the other services moves traffic by name on each deploy); the effect of a merge while the proxy traffic is pinned is documented Cloud Run behavior (the new revision gets 0%) and was not tested in production, so after any shift run `--to-latest` and confirm 100% on the new revision before trusting a smoke test.
- 2026-12-12 Phase B step 1 done (tests first): `pf-tester` added `tests/test_workload_auth.py` in `pf-svc-gateway-proxy` on branch `feat/imp-029-workload-auth-proxy` (122 tests, all red today: the `workload_policy` module does not exist; with a throwaway stub the suite showed 107 behavior failures and 15 user-path guards passing; the 47 existing tests pass untouched). Two B1-only default-policy tests must be flipped or removed in the separate enabling PR.
- 2026-12-12 B1 deployed and smoke-tested (names, status codes and lengths only): proxy PR #45 merged (merge commit `30b4bd0`); `CI / Validation` and `CI / Deploy to Cloud Run` succeeded; revision `pf-svc-gateway-proxy-00042-sbr` serves 100% on latest (`latestRevision: true`, not pinned); the rollback target is now `00042-sbr`'s predecessor `00041-llv` (the `IMP-042` floor). The five new environment variables reached the revision with values (lengths 56, 65, 21, 65, 63; no value recorded here); the deploy log has no warning from the screening loop (the only three annotations are old: the `uv` cache without a lockfile and the Node.js 20 deprecation). No error-level log event on the new revision. Smoke through the gateway: `GET /health` `200`; `GET /income/payroll` and `GET /reference/monetary-units` without a token `401`; `GET /income/payroll` with the owner's user token (Postman) `200` (about 26 s, a cold start, under the 60 s deadline), so the user path is unchanged. Still to check for B1: a real workload token returns `403` (the grants are empty) and carries `email`, `email_verified` and `sub` (condition C7); this needs a token minted for the runner service account.
- 2026-12-12 B1 live routing check (status codes and claim names only; no token or value recorded): impersonating the runner service account was denied for the owner's account (`serviceAccountTokenCreator` is not granted, and no grant was added), so the real runner token will be checked at the first manual runner run in Phase B (B2 and C7). Instead, a Google-issued ID token of the owner's own account (issuer `https://accounts.google.com`, claims `at_hash`, `aud`, `azp`, `email`, `email_verified`, `exp`, `iat`, `iss`, `sub`; segment lengths 102, 380 and 342, far under the 4096 and 8192 caps; its audience is not the workload audience) was sent through the gateway to `POST /reference/sync`: the response was `401 {"detail":"Invalid workload authentication."}`, while the same request with no token returned `401 {"detail":"Invalid user authentication."}` (the gateway's own token reaches the user path and is not classified as a workload). This verifies in production that API Gateway forwards the caller's `Authorization` in `X-Forwarded-Authorization` on the unsecured `/reference/*` routes (the contract section 3 assumption), that the proxy classifies a Google-issued token as a workload and verifies its signature and audience against Google's certificates, and that the gateway-token trap is closed. The workload token for the runner will be minted by the runner itself at Phase B; its `email`, `email_verified` and `sub` claims are the remaining C7 check.

## Status checkpoint (2026-12-12, end of session): where the work stopped and how to continue

Phase B steps 1-3 and the proxy B1 are done and deployed (proxy `00042-sbr`, user path unchanged). Step 4 (the runner) is **implemented locally but not committed, not reviewed to READY, and not deployed**. Nothing in production depends on the runner change yet.

**Done and merged or in review**
- Proxy B1: PR #45 merged and deployed; the deny-by-default workload path is live and verified (live routing check recorded above). The policy grants nothing, so every workload request is denied.
- Reference docs (step 3, option (b)): `pf-svc-reference` PR #42, open (docs and OpenAPI description only).
- Evidence and plan updates: `pf-improvements` PR #95, open.
- `GCP` environment variables exist in `pf-svc-gateway-proxy` (workload audience, runner service account email and unique ID) and in the runner repository (`PF_WORKLOAD_AUDIENCE`, `WORKLOAD_TOKEN_HOSTS`). Values are not recorded here.
- The project hooks `tests_only.py` and `tester_bash.py` were opened narrowly, on the owner's explicit order, for the runner's `test/` directory and its `.venv` test commands (with tests in `.claude/hooks/tests/`); `coder_guard.py` was NOT opened, so the runner implementation was written by the main session.

**Runner work in `../gcp-scheduler-runner` (external repository, uncommitted; the owner decided runner changes go directly to `main` without protection)**
- Tests first (by `pf-tester`): 88 new tests in `test/helpers_workload_auth.py`, `test/http_executor/test_workload_auth_request_http_executor.py`, `test/http_executor/test_workload_auth_retry_http_executor.py`, `test/config/test_workload_auth_config.py`. They failed before the code; the 114 earlier tests stayed untouched.
- Implementation (main session): `src/models.py` (`auth`, `max_attempts`, `request_id`, `retryable`), `src/http_executor.py` (typed `auth`, a token minted per attempt from the metadata server, host allowlist, 401/403 permanent, per-endpoint `max_attempts`, 300 s budget, one `X-Request-ID` per execution), `.github/workflows/deploy.yml` (PF endpoint uses `auth`, no `X-API-Key`, `timeout` 270, `max_attempts` 1; the two new variables are required and the deploy FAILS if they are missing or unsafe, because an unset template variable makes the loader fail for every endpoint; `--max-retry-attempts` 3 to 1 in both the update and create paths, and the update path runs on every deploy), `README.md`, `.env.example`.
- Local validation of that state: 214 passed, coverage 100%, `black` and `isort` clean, `pylint` 10/10 on `src` and `test`; the workflow YAML parses; the variable check was exercised under `bash -e`; the generated `env-vars.yaml` was simulated.

**Independent review (`pf-reviewer`): CHANGES NEEDED, not yet resolved**
- **H1, High, confirmed by the main session with the real libraries:** the token host allowlist uses `urlsplit`, but `requests` and `urllib3` parse the URL differently, so `https://evil.example\@gateway.pf.example/reference/sync` passes the allowlist while the request goes to `evil.example`; a token valid for the proxy audience (about an hour, non-secret audience) would be sent to a third party. Reachable through `POST /execute` with caller-supplied `endpoints` or a tampered `ENDPOINTS`. **The current runner code must not be committed or deployed until this is fixed.**
- M1: non-dict `headers`, `headers: null`, a non-string `url` and similar inputs raise exceptions that escape `execute_single_endpoint` (a 500 for the whole run); regression against the old behavior.
- M2: endpoints that share a URL can swap their request ID and configuration on retry (retry pairing is by URL).
- M3: several validation branches have only line coverage and no assertions (invalid per-endpoint `max_attempts`, non-dict `auth`, port and backslash tricks, the exact 300 s boundary, request-ID alignment).
- Low: a metadata body with inner CR/LF could reach an exception message (L1); userinfo and non-443 ports on an allowed host are accepted (L2); the allowlist guard should also live in `execute_request` (L3); the deploy check should reject a comma in the audience, verify that the PF endpoint host is in `WORKLOAD_TOKEN_HOSTS`, and its comment is imprecise (L4); `.github/DEPLOYMENT.md` still shows `--max-retry-attempts=3` and the README omits invalid `max_attempts` and the `/execute` trust-boundary note (L6, L7).

**Interrupted step:** `pf-tester` was writing the failing tests for these findings when the usage limit cut it off (reset at 20:00 America/Santiago) and the owner then stopped it; it wrote no file, so the runner still has only the 214 tests above.

**How to continue (in order)**
1. `pf-tester` (hooks are open for the runner `test/` directory): write the failing tests for H1, L3, M1, M2, M3, L1 and L2, including a property test that goes through the real `requests` and `urllib3` parsers; suggested file `test/http_executor/test_workload_auth_review_http_executor.py`.
2. Fix `src/http_executor.py` and `src/models.py`: take the effective host from the parser `requests` uses; reject a backslash, userinfo, whitespace, control characters and a port other than 443 for `auth` endpoints; put the same guard in `execute_request`; make validation total (types first, never an exception escaping, `headers: null` behaves as before); carry each result's original position to pair retries by index instead of by URL; require the metadata body to look like a token (letters, digits and `._~+/=-`).
3. Fix `deploy.yml` (no comma in the audience, host of the PF endpoint must be in `WORKLOAD_TOKEN_HOSTS`, accurate comment), `.github/DEPLOYMENT.md`, README, then run `pytest` with 100% coverage, `black`, `isort`, `pylint` (all in `envtool.sh`) and ask `pf-reviewer` again until READY.
4. With the owner's authorization, commit directly to `main` of the runner. The deploy needs the owner's manual approval in GitHub (the `GCP` environment has required reviewers). Run one manual execution while the proxy policy is still empty: the PF endpoint must return `403` and the non-PF endpoint must stay `200`; the proxy log then shows the principal and closes C7.
5. Then the proxy enabling PR (grants become `reference.sync`, separate PR, low-use window, rollback by reverting it, or in an emergency shifting traffic to the proxy revision recorded right before that merge, which is `00042-sbr` today; re-run the `describe` first and record it), a manual run, the B3 data check, B8, and the full `pf-tech-lead` and `pf-product-owner` acceptance gates.

**Pending decisions or actions for the owner**
- Merge `pf-svc-reference` PR #42 and `pf-improvements` PR #95 (and this checkpoint, once committed).
- Approve the runner deploy in GitHub when it comes.
- Decide whether to delete the stale `ENDPOINTS` variable in the runner's `GCP` environment (the workflow does not use it).
- The root `AGENTS.md` and `.claude/` have the owner's own uncommitted work; the hook edits made in this session sit inside it and should be reviewed before committing.

