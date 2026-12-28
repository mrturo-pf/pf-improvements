# Recommendation: backend user-context trust model (first cut)

Date: 2026-12-25

Status: approved by the owner on 2026-12-25 (conversation); implemented: steps 1 to 6 done (2026-12-25 and 2026-12-28); open follow-ups are listed in `plan.md`; product and technical gates passed with conditions (2026-12-23 reviews, re-gate 2026-12-25, conditions applied)

Level: L

Scope: First cut of `IMP-036` (Queue rank 16): an in-code proxy-identity check in `pf-svc-user` for every route except `GET /health`, a dedicated proxy header, and narrower deployer IAM (revised 2026-12-25: no project-level `serviceAccountUser` for the `pf-svc-user`, `pf-svc-income` and `pf-svc-reference` deployers; the `pf-svc-user` deployer `run.admin` removal moved to the full scope). The full scope (`pf-svc-income`, `pf-svc-reference`, `pf-ops-billing`, the option comparison for the other backends and the `IMP-042` proxy notes) stays in the pre-allowlist package.

Related artifacts: `brief.md` (Amendment 1); `plan.md`; `modules/pf-svc-user/THREAT-MODEL.md` (gap K1); `records/IMP-056-ecosystem-billing-report/recommendation.md` section 5 (analogous residual); `records/IMP-063-*` (criterion 5)

Product-review: APPROVED WITH CONDITIONS (2026-12-23; re-gate 2026-12-25, conditions applied; an input to the owner's approval)

Tech-review: APPROVED WITH CONDITIONS (2026-12-23; re-gate 2026-12-25, conditions applied; an input to the owner's approval)

Approved: 2026-12-25 by the owner (conversation)

Superseded-by: none

## 1. Executive recommendation

| Option | Control | Verdict |
| --- | --- | --- |
| **A. In-code proxy-identity check** | `pf-svc-user` verifies a Google ID token that only the proxy sends, in a dedicated header | Recommended for the first cut |
| **B. IAM complement** | Narrower deployer IAM (no project-level `serviceAccountUser` for three deployers) so a deployer cannot obtain the proxy identity | Recommended together with A; not enough alone |
| C. Signed user context | The proxy signs `X-PF-User-*`, backends verify the signature | Deferred to the full scope |

B alone is rejected: IAM leaves every project-level invoke holder able to forge the headers, and it does not satisfy the root rule "Trusted caller context" (a `pf-svc-*` backend must verify the proxy runtime identity). A closes that for `pf-svc-user`; B reduces who can reach the service at all and removes the deployer from the invoke set.

Cost impact: $0 (no new service, no Secret Manager version, no extra instance; one certificate fetch per cold start, free). Cheaper alternatives: none; this is already free.

## 2. Current-code evidence

- `pf-svc-user` `api.py:99-117`: `_user_id_header` only checks that `X-PF-User-ID` is a positive integer. `api.py:120-137`: `deactivate_self` trusts `X-PF-User-ID` and `X-PF-Auth-Time`. `api.py:151-155`: the introspection route accepts caller-supplied claims with no caller check. No middleware, `Authorization` handling or token verification exists in `src/user_service/`.
- Proxy (`modules/pf-svc-gateway-proxy/src/pf_svc_gateway_proxy/main.py`): the proxy already mints a Google ID token for each backend (about `:211-217`), sends the introspection call to `pf-svc-user` (about `:659-683`) and forwards business requests (about `:768-771`). Line numbers are approximate and are re-verified in step 1.
- `USER_URL` is set in the proxy `deploy.yml:25`; the token audience equals the backend URL.
- `deploy-reusable.yml` smoke test only calls `/health`, so a deployer needs invoke only for that path.

## 3. Contract

ASGI middleware in `pf-svc-user`, on every route except `GET /health`, running before body validation and before any repository or database access.

- Header: `X-PF-Proxy-Token`, a copy of the Google ID token the proxy already mints. The proxy sends it only to `pf-svc-user` (the introspection call and the forwards), never to income, reference or billing, and never forwards a caller-supplied value.
- Verifier: `google.oauth2.id_token.verify_oauth2_token` run through `asyncio.to_thread`; audience exactly `USER_URL`; `email_verified` true; `email` equals the proxy runtime service account, compared case-insensitively. Pinning `sub` as well is an optional hardening (open item).
- The proxy email and the audience are code constants in `pf-svc-user`: no environment variable, no `pf-svc-common` workflow change, no `extra_env_vars` input.

| Code | Reason code | When |
| --- | --- | --- |
| 503 | `PROXY_IDENTITY_NOT_CONFIGURED` | a constant is empty or invalid; every protected route is rejected without calling the verifier |
| 401 | `PROXY_AUTH_REQUIRED` | header missing |
| 401 | `PROXY_AUTH_INVALID` | token fails verification, wrong audience, unverified email |
| 503 | `PROXY_AUTH_UNAVAILABLE` | the certificate fetch fails (transport error) |
| 403 | `CALLER_NOT_PERMITTED` | a valid token for another identity |

The token and the email are never logged. The new check adds no `X-Request-ID` behavior: `pf-svc-user` does not implement it (its `AGENTS.md` says so; the gap is tracked in pf-base#57), and the proxy preserves and forwards it.

Why a dedicated header: whether Cloud Run keeps or strips the `Authorization` signature for a service with IAM invocation is unverified, and the design must not depend on it. A separate header is independent of that.

## 4. Steps

One implementation run per step. Order: proxy, then `pf-svc-user`.

| # | Owner | Step | Tests / evidence |
| --- | --- | --- | --- |
| 0 | `pf-agt-cloud-auditor` or owner (read-only) | DONE 2026-12-25: IAM reads (invoke holders, `actAs` and `serviceAccountTokenCreator` on the proxy runtime SA, project-level `run.admin` and `serviceAccountUser` holders, `status.url` vs `USER_URL`); see section 10 | recorded in the plan and section 10 |
| 1 | coder, `pf-svc-gateway-proxy` | The proxy adds `X-PF-Proxy-Token` | `test_user_backend_receives_proxy_token`, `test_introspection_carries_proxy_token`, `test_other_backends_never_receive_proxy_token`, `test_caller_supplied_proxy_token_is_not_forwarded` |
| 2 | `pf-agt-tester`, `modules/pf-svc-user/tests/contract/test_proxy_caller_contract.py` | Contract tests before the code | `test_business_routes_reject_non_proxy_token_without_repository_call`, `test_introspection_rejects_non_proxy_token_and_provisions_nothing`, `test_missing_proxy_token_is_401`, `test_invalid_proxy_token_is_401`, `test_unverified_email_proxy_claims_is_401`, `test_proxy_token_is_accepted_on_business_route`, `test_verifier_receives_configured_audience`, `test_health_stays_public_without_token`, `test_unset_proxy_identity_config_rejects_every_protected_route`, `test_forged_auth_time_deactivation_from_non_proxy_caller_leaves_user_active` |
| 3 | coder, `pf-svc-user` | The middleware; existing tests fixed through a fixture or `dependency_overrides`, never a runtime flag; `docs/api.md`; `AGENTS.md` (Trusted context, `tests/contract/`); `THREAT-MODEL.md` (drop K1, P1, I1, add the new invariant) | unit and contract tests, `check_docs` 0 findings |
| 4 | owner | Deployed smoke right after the deploy, before the invoke binding is removed (brief criterion 5) | recorded in the plan |
| 0b | `pf-agt-cloud-auditor` or owner (read-only) | DONE 2026-12-25 (owner Cloud Shell reads; results in section 10; secret-level IAM, custom-role permission lists and conditional or inherited bindings still unread, non-blocking). Evidence gap: list every project-level `secretmanager.*` holder, and the `actAs` / `serviceAccountUser` holders on the `pf-svc-user` runtime SA and on the identity-outbox job runtime SA. The other roles listed in step 0 were summarized loosely, not exhaustively | recorded in the plan and section 10 |
| 5 | owner or operator | Only after the step 4 smoke passes, never during `IMP-025` or `IMP-031` work. (a) First ADD, on each deployer's own runtime SA, `actAs` set on the service account resource (not project level) for `pf-svc-user-deployer`, `pf-svc-income-deployer` and `pf-svc-reference-deployer`; plus `roles/run.developer` on the `pf-svc-user` service and `roles/artifactregistry.writer` on the `pf-svc-user` repository. (b) Then remove the project-level `roles/iam.serviceAccountUser` bindings with targeted `remove-binding` calls, one deployer at a time; wait for IAM propagation before testing. (c) One proof deploy per narrowed deployer via `workflow_dispatch` on unchanged `main`, never together with the step 3 code merge and only after the step 4 smoke, in the order `pf-svc-user`, reference, income, stopping at the first failure. The log must show WIF auth succeeded and did not fall back to `GCP_SA_KEY` (`pf-svc-common` gcp-auth action); the revision read and update-traffic steps must succeed and the smoke must pass; record any "Setting IAM policy failed" warning from `--no-allow-unauthenticated` and repeat the invoker listing afterwards. Project-level `run.admin` is not removed in the first cut (moved to the full scope, 2026-12-25). Save a before-state policy snapshot as evidence only | snapshot, deploy runs, the step 0 and 0b listings repeated after, and the observable post-state: the proxy runtime SA policy lists only the proxy deployer and the Google-managed agent for `serviceAccountUser`, and no project-level `serviceAccountUser` remains for the three deployers |
| 6 | `pf-agt-sec-reviewer` | Review of the diff, reading both `THREAT-MODEL.md` files at the base commit; closes `IMP-063` criterion 5 | verdict in the plan change log |

Rollback per step:

- Code (steps 1 and 3): shift Cloud Run traffic to the previously recorded revision, then revert the PR. Record the previous revision name before merging.
- IAM (step 5): the owner re-adds the exact removed (member, role) pairs with targeted `add-binding` calls, the failed deployer first. The before-state snapshot is evidence only and is not the restore mechanism: a changed etag makes a full `set-iam-policy` fail or overwrite concurrent changes.
- If `--no-allow-unauthenticated` or the revision read really fails in a proof deploy, do not re-grant `run.admin`: stop and let the owner choose a narrow custom role or a `pf-svc-common` change (this conflicts with the `IMP-025` first slice).
- Step 2 and docs: revert.

## 5. Risks

- A wrong constant locks out every user. The service never refuses to start because the constants are non-empty by construction; the monkeypatched empty case is covered by a test, and the deployed smoke is required.
- The token is visible to `pf-svc-user` code; guideline G1 (never log it) applies.
- Unverified: certificate-fetch latency on a cold start; whether metadata-server tokens carry the `email` claims the verifier expects; whether the resource-level roles are enough for a deploy (each narrowed deployer needs one proof deploy; a failed deploy blocks the deployer until its removed bindings are re-added); whether `run.developer` (held by the GitHub deployer) allows invoke (inferred, not verified).
- Inference, not demonstrated: because the `pf-svc-user`, `pf-svc-income` and `pf-svc-reference` deployers hold project-level `serviceAccountUser` and all five deployers hold `run.admin`, each can deploy a service running as the proxy runtime SA and obtain a token that passes the in-code check. Narrowing invokers alone only stops callers who cannot deploy; hence step 5 removes the project-level `serviceAccountUser`.
- Residual after step 5 (inference, not demonstrated; accepted by the owner 2026-12-25 until the full scope): any principal holding `run.services.update` on `pf-svc-user` or the proxy plus `actAs` on any service account (today the other four deployers; `github-actions-deployer` was unknown on 2026-12-25 and, as of 2026-12-28, holds no `actAs` at project or runtime-SA scope, see section 12) can replace that service's code and so bypass the in-code check. `THREAT-MODEL.md` must carry it later.
- Residual (inference, not demonstrated; accepted 2026-12-25): `pf-svc-reference-deployer` holds project-level `secretmanager.admin`, so it can read the `pf-svc-user` database URL and write `USR_` tables directly (including irreversible deactivation), bypassing the API and brief criterion 3. Proposed follow-up for the owner, not registered: a new improvement item to narrow it to resource-level secret access.
- Side benefit: after step 5 the three deployers can no longer act as the identity-outbox job runtime SA.
- Follow-up, not blocking: the `pf-svc-user` setup comment in `modules/pf-svc-user/.github/workflows/deploy.yml` was updated on 2026-12-28 (PR 40; step 5c done). The `pf-svc-income` and `pf-svc-reference` `deploy.yml` setup comments and `modules/pf-svc-income/docs/deployment.md` still describe the old single-service-account, JSON-key (`GCP_SA_KEY`) design with project-level `run.admin` and `serviceAccountUser`; they need a rewrite of the whole block in the full scope (step 5c', owner: the owner, due before the allowlist opens, `IMP-040`), or a rebuild re-grants them.
- Effort estimate for the first cut: 3-4 days.

## 6. Sequencing

Never in parallel with `IMP-031` (`pf-svc-user` `api.py`) or the `IMP-025` first slice (`pf-svc-common` deploy workflow and deployer roles). The earlier note that the `IMP-047` matrix refresh runs before `IMP-036` no longer holds (open item).

## 7. Accepted residual

Accepted by the owner on 2026-12-25 (conversation): `pf-svc-income`, `pf-svc-reference` and `pf-ops-billing` stay on Cloud Run IAM only until the full `IMP-036` scope, and the acceptance expires before the allowlist opens (`IMP-040` is already blocked by the full `IMP-036`). Analogous residual in `IMP-056`: a project-level invoke holder can call billing directly. Result of step 0 goes into `THREAT-MODEL.md` as residual.

For `pf-svc-income`, `pf-svc-reference` and `pf-ops-billing` the in-code check stays absent: they rely on Cloud Run IAM alone (the accepted residual stays). Residual dated 2026-12-25 after the first cut: project-level `run.admin` stays with all five deployers (including `pf-svc-user-deployer`) and the proxy deployer stays trusted; their `run.admin` removal is in the full scope. Accepted by the owner on 2026-12-25 until the full scope: (1) a principal with `run.services.update` on `pf-svc-user` or the proxy plus `actAs` on any service account (today the other four deployers; `github-actions-deployer` was unknown on 2026-12-25 and, as of 2026-12-28, holds no `actAs` at project or runtime-SA scope, see section 12) can replace that service's code and bypass the in-code check (inference, not demonstrated); `THREAT-MODEL.md` must carry it later; (2) `pf-svc-reference-deployer` holds project-level `secretmanager.admin`, so it can read the `pf-svc-user` database URL and write `USR_` tables directly, bypassing the API and criterion 3 (inference, not demonstrated); proposed follow-up for the owner: an item to narrow it (not registered). The owner also accepted real deploys of the live income and reference services, in the order `pf-svc-user`, reference, income, stopping at the first failure.

## 8. Debts

- Certificate caching (the fetch happens per cold start and per refresh).
- The invitation-accept flow trusts the email from the client body (`api_types.py:92-99`); moved to the full scope.

## 9. Open items

- Cleanup follow-up: remove the stale deleted `run.admin` member (a deleted former proxy deployer) from the project policy (owner or operator; not part of the first-cut gates).
- Pin `sub` as well as the email: yes or no.
- Roadmap note on `IMP-047` (see section 6): superseded in `portfolio-roadmap.md` on 2026-12-25 (done).

## 10. Step 0 evidence (IAM reads, 2026-12-25)

Sanitized: short service account names, no project identifiers, no personal emails. Read-only.

- Service-level `roles/run.invoker`: `pf-svc-user`: proxy runtime SA and `pf-svc-user-deployer`; `pf-svc-income`: proxy and `pf-svc-income-deployer`; `pf-svc-reference`: proxy and the `pf-svc-income` runtime SA (the documented transitional call); `pf-ops-billing`: proxy only. No other identity, so the `IMP-055` operator SA holds no invoke on `pf-svc-user`.
- Proxy runtime SA policy: `iam.serviceAccountUser` held by `pf-svc-gateway-proxy-deployer` and the Google-managed service agent; `iam.serviceAccountTokenCreator` held only by the Google-managed service agent.
- Project policy: `roles/run.admin` held by all five deployers (`pf-ops-billing-deployer`, `pf-svc-gateway-proxy-deployer`, `pf-svc-income-deployer`, `pf-svc-reference-deployer`, `pf-svc-user-deployer`) plus one stale deleted member (cleanup follow-up, section 9). `roles/iam.serviceAccountUser` at project level: `pf-svc-income-deployer`, `pf-svc-reference-deployer`, `pf-svc-user-deployer`. No project-level `run.invoker` or `serviceAccountTokenCreator`. One human owner. `roles/editor`: two default service agents. The scheduler operator holds only its custom role `pfSchedulerOperator`. `pf-api-gateway` is not in the project policy. `github-actions-deployer` holds `cloudscheduler.admin` and `run.developer` (whether `run.developer` allows invoke is inferred, not verified). Other roles: `pf-svc-reference-deployer` also holds `secretmanager.admin`; the proxy deployer holds `cloudbuild.builds.editor` and similar.
- `pf-svc-user` `status.url` equals the proxy `USER_URL` (owner ran `describe`).
- Finding (inference, not demonstrated): see section 5; it drove the expanded step 5.
- Evidence gap (technical re-gate, 2026-12-25): the roles above were summarized loosely, not listed exhaustively. Step 0b closes it (all project-level `secretmanager.*` holders; `actAs` and `serviceAccountUser` holders on the `pf-svc-user` runtime SA and on the identity-outbox job runtime SA).
- Environment note: `gcloud run services get-iam-policy` fails from the owner's workstation with a VPC Service Controls violation (`SECURITY_POLICY_VIOLATED`), and the auditor's per-service read was also denied. Cloud Shell works after `gcloud auth login`. `describe` works from the workstation.

### Step 0b results (2026-12-25, owner Cloud Shell reads, read-only)

Sanitized: short service account names, no project identifiers, no personal emails.

- Project-level `roles/secretmanager.*`: only `pf-svc-reference-deployer` holds one (`secretmanager.admin`). Nobody holds `secretmanager.secretAccessor` or `secretmanager.secretVersionManager` at project level.
- Project-level `roles/iam.serviceAccountUser`: `pf-svc-income-deployer`, `pf-svc-reference-deployer`, `pf-svc-user-deployer`. No project-level `iam.serviceAccountTokenCreator`.
- The `pf-svc-user`, `pf-svc-income` and `pf-svc-user-identity-outbox` runtime SAs have NO service-account-level bindings. Their effective `actAs` comes only from the project-level grant to the three deployers, so step 5(a) must ADD `actAs` on the `pf-svc-user` runtime SA for `pf-svc-user-deployer` and on the `pf-svc-income` runtime SA for `pf-svc-income-deployer` before step 5(b).
- The `pf-svc-reference` runtime SA already has `iam.serviceAccountUser` held directly by `pf-svc-reference-deployer`, so for reference only the project-level binding is removed.
- The outbox runtime SA also holds the custom role `pfIdentityOutboxRuntime` at project level. After the removal no deployer can act as the outbox SA; its job is deployed by hand by the owner.
- Read later (2026-12-28, section 12): secret-level IAM, the custom-role permission lists, Artifact Registry repository policies, bucket policies and the absence of an organization or folder ancestor; see "Read-only IAM evidence, second read".

## 11. Steps 1 to 4 evidence (2026-12-25)

Sanitized: short service account names, no hosts, project identifiers or personal emails.

- Deployed: `pf-svc-gateway-proxy` PR 55 (merged as 8035212) and `pf-svc-user` PR 36 (merged as 64f2f17), both deployed with success. The previous `pf-svc-user` revision name was not re-verified before the merge (the auditor had read `pf-svc-user-00022-wxp` earlier); rollback was not needed.
- Positive smoke (owner, Postman, collection `pf-svc-user` / List workspaces through the API Gateway with the owner's Identity Platform JWT; no API key, the `X-API-Key` header is retired): 200 OK, body `[]` (the owner has no workspaces), 410 B, 14.11 s on the first call. The likely cause of the delay is the cold start of the scale-to-zero services plus a certificate fetch (inference); a warm repeat is a follow-up check. This shows that the proxy introspection call and the forward both pass the verifier in production: the proxy token carries `email` and `email_verified`, the audience matches, and `pf-svc-user` reaches Google for certificates.
- Negative smoke (main session, direct calls to the `pf-svc-user` Cloud Run URL with the owner's gcloud identity token, a principal holding `run.invoker`): business route with a forged `X-PF-User-ID` and no proxy header gives 401 `PROXY_AUTH_REQUIRED`; introspection with an empty body and no proxy header gives 401 `PROXY_AUTH_REQUIRED` (rejected before body validation); a business route with the owner's non-proxy Google token in `X-PF-Proxy-Token` gives 401 `PROXY_AUTH_INVALID`; no credentials gives 403 from Cloud Run IAM before the app. The 403 `CALLER_NOT_PERMITTED` path could not be produced in this first run (the user-account token has a different audience); it was produced live later the same day (next bullet). The probes were chosen to change nothing; `/me/deactivate` was never called.
- Live 403 probe (main session, 2026-12-28 about 19:39 UTC, on the owner's explicit command): the owner's account could not impersonate `pf-svc-user-deployer`, so a script temporarily added `roles/iam.serviceAccountTokenCreator` for the owner's account on that service account only (resource-level), then made two direct calls to the `pf-svc-user` Cloud Run URL (Cloud Run IAM via the owner's identity token; `X-PF-Proxy-Token` with a Google ID token of `pf-svc-user-deployer`, audience = the service URL, email verified, not the proxy). Result: HTTP 403 `{"detail":"CALLER_NOT_PERMITTED"}`; control without `X-PF-Proxy-Token`: HTTP 401 `{"detail":"PROXY_AUTH_REQUIRED"}`. The request was a GET to `/workspaces/<random uuid>/members`, rejected before any handler, no state change. The binding was removed and the service account policy verified equal to the pre-change snapshot; the owner's account holds neither role. Neither response carried `X-Request-ID` although the request sent one (the known deviation, pf-base#57). The 503 paths and the `/me/deactivate` rejection remain contract-test-only.
- Gates: `pf-svc-user` `make check` 171 tests, 100% coverage, Trivy clean; contract tests 49 passed. Proxy diff review READY, security review CLEAR. `pf-svc-user` diff review READY twice; security review FINDINGS then no Critical, High or Medium (one Low accepted debt, see the plan change log).
- Follow-ups (not gates): pre-existing mypy error in the proxy `main.py` near line 786; warm repeat of the positive smoke; note in the `IMP-063` plan that criterion 5 is closed.

## 12. Step 5 execution evidence (2026-12-28)

- Executed by the owner's gcloud session with a staged script (add, remove-user, remove-reference, remove-income, verify). Added: `actAs` on the `pf-svc-user` runtime SA for `pf-svc-user-deployer` and on the `pf-svc-income` runtime SA for `pf-svc-income-deployer`; `run.developer` on service `pf-svc-user` and `artifactregistry.writer` on repository `pf-svc-user` (`us-central1`) for `pf-svc-user-deployer`. Removed project-level `roles/iam.serviceAccountUser`: `pf-svc-reference-deployer` (about 16:27 UTC) and `pf-svc-income-deployer` (about 16:55 UTC; audit log `SetIamPolicy` 16:54:47Z). The `pf-svc-user-deployer` project-level binding was already absent at the start; the owner removed it in the project `SetIamPolicy` of 2026-12-25 19:08:49Z (after the PR 36 deploy, before step 5), confirmed 2026-12-28 by the Cloud Audit Logs: the only project-level `SetIamPolicy` in that window, and its delta is exactly REMOVE (`pf-svc-user-deployer`, `roles/iam.serviceAccountUser`) with no other binding affected. Rollback pairs: (`pf-svc-user-deployer`, `roles/iam.serviceAccountUser`), (`pf-svc-reference-deployer`, `roles/iam.serviceAccountUser`), (`pf-svc-income-deployer`, `roles/iam.serviceAccountUser`); use `gcloud projects add-iam-policy-binding ... --condition=None` (the policy has conditional bindings).
- Proof deploys (`workflow_dispatch` on unchanged `main`), all success: `pf-svc-user` run 52335409004 (2026-12-28 16:23 UTC, HEAD 64f2f17; it created revisions 00027-pdh and 00028-m7p, the live revision is 00028-m7p; 00026-6bh is the revision before this run (same image as 00027-pdh), created on 2026-12-25 at 19:15 UTC by run 51834456861), `pf-svc-reference` run 52340269685 (HEAD 319b89b plus `pf-svc-common` PR 87), `pf-svc-income` run 52342008850. Each: WIF auth succeeded, `GCP_SA_KEY` step skipped, revision read and update-traffic passed, "Verified 100% traffic", `/health` smoke passed, no "Setting IAM policy failed".
- Post-state: no project-level `serviceAccountUser` member; on the user, income and reference runtime SAs only the own deployer; on the proxy runtime SA only `pf-svc-gateway-proxy-deployer` and the API Gateway service agent. Criterion 4 met.
- The first reference attempt (run 52336974657) failed at Test & lint (jscpd) before the deploy step, so it proved nothing about IAM; cause: unpinned `npx jscpd` (5.4.4 or later reports 5 clones that 5.4.3 does not); fixed by `pf-svc-common` PR 87 (default 5.4.3), outside IMP-036 scope. The pin has no integrity check or lockfile (consider `--ignore-scripts`); a stability fix, not a security fix.
- Revision pairs in the deploy logs (income 00083 then 00084, reference 00053 then 00054) are the normal two-revision pattern of the workflow, created by each service's own deployer; not an incident.
- Security review (`pf-agt-sec-reviewer`): no Critical or High; one Medium (revision pairs, explained) and Low items (user deployer removal, listed as unconfirmed by that review and confirmed 2026-12-28 as the owner's 2026-12-25 19:08:49Z removal, see above; jscpd pin). Unverified (no network): org, folder and project `serviceAccountTokenCreator`, `serviceAccountOpenIdTokenCreator`, `serviceAccountAdmin`, owner and editor bindings; conditional or inherited bindings; `workloadIdentityUser` on the deployer SAs; whether the legacy `GCP_SA_KEY` keys still exist; invoker lists after the deploys; whether the `deploy-reusable` jscpd step holds `id-token` or secrets.
- Residuals unchanged (accepted 2026-12-25): project-level `run.admin` for all five deployers (own-SA code replacement on `pf-svc-user`; inference, not demonstrated); `pf-svc-reference-deployer` `secretmanager.admin` (inference, not demonstrated); the deleted `pf-gateway-proxy-deployer` `run.admin` member (step 5b). New consequence: no CI path can update the identity-outbox job (no deployer `actAs` on its runtime SA); the owner redeploys it by hand after each `pf-svc-user` deploy that changes its code.
- Hardening follow-ups (not registered): alert on IAM policy changes for the proxy and user runtime SAs; the plan's step 5c (`pf-svc-user` setup comment) is done 2026-12-28 (PR 40); step 5c' (income and reference setup comments) stays in the full scope.

### Read-only IAM evidence after step 5 (2026-12-28, owner gcloud session, sanitized)

- Resolved 2026-12-28 (see the "`pf-payroll` resolved" entry in `plan.md`): `pf-payroll` is the former name of `pf-svc-income`, not a separate repository, and the stale alias member was removed from the binding by the owner's session; income deploy run 52353736378 passed. Finding as read before the resolution: the `roles/iam.workloadIdentityUser` binding on `pf-svc-income-deployer` accepts two repositories by `attribute.repository`: `mrturo-pf/pf-svc-income` and `mrturo-pf/pf-payroll`. `pf-payroll` is not in the PF repository map. The deployer holds project-level `run.admin` and `actAs` on the `pf-svc-income` runtime SA, so a workflow in that repo could deploy as the income deployer (inference, not demonstrated; whether `pf-payroll` is legacy, private or public is unknown). Proposed for the owner at that time: confirm the repo and remove the binding if unused. The other four deployers (`pf-svc-user`, `pf-svc-reference`, `pf-ops-billing`, `pf-svc-gateway-proxy`) accept only their own repository.
- The project has no organization or folder ancestor (`get-ancestors` returns only the project), so there are no inherited bindings; this closes that unknown of the security review.
- Project-level roles: no holder of `serviceAccountTokenCreator`, `serviceAccountOpenIdTokenCreator`, `serviceAccountAdmin` or `serviceAccountKeyAdmin`; `roles/owner` is the human owner only; `roles/editor` is two default service agents; `run.admin` unchanged (five deployers plus the deleted `pf-gateway-proxy-deployer`); `run.developer`: `github-actions-deployer`; `secretmanager.admin`: `pf-svc-reference-deployer` only. Conditional bindings seen earlier belong to the `pf-agent` read identities and the `pf-ops-billing` parameter read, none to a deployer.
- Invoker lists after the three deploys equal the 2026-12-25 listing: `pf-svc-user` (proxy, `pf-svc-user-deployer`), `pf-svc-income` (proxy, income deployer), `pf-svc-reference` (proxy, `pf-svc-income` runtime SA), `pf-ops-billing` (proxy only).
- Runtime SA policies: user, income and reference each have `serviceAccountUser` held only by their own deployer; the identity-outbox runtime SA has an empty policy; the proxy runtime SA has `serviceAccountTokenCreator` only for the Google-managed API Gateway service agent and `serviceAccountUser` for the proxy deployer and that agent.
- Deployer SAs hold `serviceAccountTokenCreator` on themselves plus the WIF principal (expected). User-managed keys: none on the five deployers; `github-actions-deployer` has two, both disabled (not deleted), and holds no `actAs` at project level or on any runtime SA (closes that unknown of the 2026-12-25 residual for that scope).
- Read afterwards, see the next subsection (secret-level IAM, custom-role permission lists, Artifact Registry, buckets).

### Read-only IAM evidence, second read (2026-12-28, owner gcloud session, sanitized)

`gcloud storage` failed on this machine, so the buckets were read over the Storage REST API with the owner's access token.

- Custom roles: `pfAgentCloudRead` has 27 permissions, all get, list or getIamPolicy on IAM roles, service accounts and keys, Cloud Run, Cloud Scheduler and projects; no impersonation, token minting, deploy or IAM write. `pfIdentityOutboxRuntime` has exactly one permission, `firebaseauth.users.update`. `pfSchedulerOperator` has exactly `cloudscheduler.jobs.enable`, `pause` and `run`. Each is bound at project level to one service account only (the agent cloud-read, identity-outbox runtime and scheduler-operator service accounts).
- Secret-level IAM, all five secrets: only `roles/secretmanager.secretAccessor` for the owning service's runtime service account(s); `PF_SVC_USER_DATABASE_URL` is read by the `pf-svc-user` and `pf-svc-user-identity-outbox` runtime service accounts; no secret-level admin binding.
- Artifact Registry, seven repositories in the one region: `pf-svc-user` has `artifactregistry.writer` for `pf-svc-user-deployer` only; `gcp-scheduler-runner` has `writer` for `github-actions-deployer`; the other five (including `pf-svc-income`, `pf-svc-reference`, `pf-ops-billing`) have no repository-level bindings and depend on the known project-level roles.
- Buckets, five: only the default project owner, editor and viewer legacy bindings, plus the proxy deployer's `objectCreator` and legacy reader on one `run-sources` bucket. Two `run-sources`-style buckets still carry bindings of the deleted former proxy deployer (`storage.admin`, `objectAdmin`): same stale-member cleanup as step 5b. The bucket `pf-payrolls` (a leftover of the old `pf-payroll` name; contents not read) has uniform bucket-level access and public access prevention enforced.
- Conclusion: no new route to obtain a proxy-identity token or to deploy code onto `pf-svc-user` was found.
- Still not read: the effective permissions of the two default editor service agents (already recorded, not re-judged), per-object ACLs and bucket contents. Organization-level policy: none (no ancestor).
- New small follow-ups, no owner yet (the owner decides): remove the deleted-principal bindings on the two `run-sources` buckets together with step 5b; check what `pf-payrolls` still holds and whether it is needed.
