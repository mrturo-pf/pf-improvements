# Brief: backend user-context trust model

Date: 2026-12-11

Status: approved by the owner on 2026-12-25 (conversation), including Amendment 1 first cut as amended; implemented: steps 1 to 6 done (2026-12-25 and 2026-12-28); open follow-ups are listed in `plan.md`; first cut at Project Queue rank 16 since 2026-12-23; the full scope stays in the pre-allowlist package

Level: L

Type: security

Product-review: APPROVED WITH CONDITIONS (2026-12-23; re-gate 2026-12-25, conditions applied; an input to the owner's approval)

Tech-review: APPROVED WITH CONDITIONS (2026-12-23; re-gate 2026-12-25, conditions applied; an input to the owner's approval)

Approved: 2026-12-25 by the owner (conversation)

Superseded-by: none

Scope: Close the gap that any identity allowed to invoke a backend Cloud Run service (deployer service accounts, project-level operator roles) can act as any user by sending forged `X-PF-User-ID` and `X-PF-User-Status` headers, because the backends trust those headers and rely only on IAM to restrict the caller.

## Objective

Close the gap that any identity allowed to invoke a backend Cloud Run service (deployer service accounts, project-level operator roles) can act as any user by sending forged `X-PF-User-ID` and `X-PF-User-Status` headers, because the backends trust those headers and rely only on IAM to restrict the caller.

## Non-objectives

- No change to how the proxy validates the user's Identity Platform JWT.
- No change to workspace sharing or to the income ownership model.

## Affected repositories

`pf-base`, `pf-svc-gateway-proxy`, `pf-svc-income`, `pf-svc-user`, `pf-svc-reference`, `pf-svc-common`

## Current behavior

- `pf-svc-income` and `pf-svc-user` trust `X-PF-User-ID` and `X-PF-User-Status` from the caller; the only control on who can send them is Cloud Run IAM.
- Today's invokers: `pf-svc-income` accepts the proxy identity and its own deployer service account; `pf-svc-user` accepts the proxy identity and its own deployer; `pf-svc-reference` accepts the proxy identity and the `pf-svc-income` identity (the documented transitional call).
- By design, `pf-svc-income` accepts any request that reaches it carrying one valid `X-PF-User-ID` and `X-PF-User-Status: ACTIVE`. The IMP-021 verification confirmed, with an operator identity against the private service, that missing, malformed, or non-active contexts are rejected; it deliberately never sent a valid active context, so acting as an arbitrary user is inferred from the code, not demonstrated.
- Any identity allowed to invoke a backend (a deployer service account, or an operator with a project-level role) can therefore act as any user.
- Reported by the retrospective technical review of IMP-021 (a read-only agent; code references are in `records/IMP-021-multi-user-workspaces/plan.md` section 12). Re-verify each point in the code as the first step of the plan. `pf-svc-user` trusts the `X-PF-Auth-Time` header and does not check the user status header, so any identity allowed to invoke it can forge a recent authentication time and call self-deactivation for any user id. Self-deactivation is irreversible (there is no reactivation endpoint), so this includes the legacy owner. Project-level operator roles can also invoke the backends: an operator invoked income directly during the IMP-021 verification.

Discovered in: `records/IMP-021-multi-user-workspaces/evidence/income-direct-fail-closed-2026-12-11.md (an operator identity can call income directly)`.

## Constraints

- Prefer the cheapest viable option (free tooling, scale-to-zero); state cost impact and the cheaper alternatives considered.
- Must keep the proxy as the single trusted producer of user context and preserve `X-Request-ID` propagation.
- Must not weaken the existing fail-closed contract.

## Acceptance criteria

1. A documented trust model states who may invoke each backend and what a non-proxy caller can and cannot do.
2. A decision (recommendation) compares at least: a stricter invoker set, a signed or verifiable user context, and propagating the user token to the backends, with cost and operability.
3. The chosen control, or an explicitly accepted risk, is implemented or recorded, with tests showing that a non-proxy caller cannot act as an arbitrary user.
4. Postman, API documentation, and the proxy and service contracts are updated in the same change set.
5. The irreversible self-deactivation cannot be triggered by a caller other than the proxy acting for the authenticated user, with a test, and the model states what project-level invokers can do.

## Change log

- 2026-12-18 (intake review): add `pf-ops-billing` to the affected repositories and to the trust-model scope of criterion 1 (who may invoke each backend). Related residual risk recorded in `IMP-056`: only the runner principal reaches billing through the proxy, and a project-level invoke holder can call it directly.
- 2026-12-25 (owner, conversation): Amendment 1 frozen. Product and technical gates returned APPROVED WITH CONDITIONS; the recommendation gate is pending. Decisions: new dedicated header `X-PF-Proxy-Token`; an empty or invalid proxy-identity constant returns 503 `PROXY_IDENTITY_NOT_CONFIGURED`; narrower deployer IAM for `pf-svc-user` first (superseded for the actAs part on 2026-12-25, see the next entry); proxy email and token audience are code constants (no environment variable, no `pf-svc-common` change). First-cut criteria 2, 4, 5 and 6 reworded accordingly. Residual risk for `pf-svc-income`, `pf-svc-reference` and `pf-ops-billing` accepted until the full scope (see `recommendation.md`).
- 2026-12-25 (owner, conversation): step 0 IAM reads done (sanitized in `plan.md` and `recommendation.md` section 10). First cut EXPANDED: remove project-level `roles/iam.serviceAccountUser` from `pf-svc-user-deployer`, `pf-svc-income-deployer` and `pf-svc-reference-deployer` (each keeps `actAs` only on its own runtime service account, as a service-level binding), and remove project-level `roles/run.admin` from `pf-svc-user-deployer` in favor of resource-level roles. Run.admin removal for the other deployers stays in the full scope. Reason (inference, not demonstrated): a deployer with project-level `serviceAccountUser` and `run.admin` can deploy a service running as the proxy runtime service account and obtain a token that passes the in-code check. This supersedes the earlier "`pf-svc-user` first only" decision for the actAs part. Criterion 4 of the first cut and the Amendment 1 first-cut paragraph updated.

- 2026-12-25 (owner, conversation; re-gates): product and technical re-gates APPROVED WITH CONDITIONS. Owner decisions: (1) accepted, dated 2026-12-25 until the full scope, the residual that a principal with `run.services.update` on `pf-svc-user` or the proxy plus `actAs` on any service account can replace that service's code and bypass the in-code check (inference); (2) accepted the residual that `pf-svc-reference-deployer` holds project-level `secretmanager.admin` (inference); a follow-up item to narrow it is proposed for the owner, not registered; (3) project-level `run.admin` removal for `pf-svc-user-deployer` moves out of the first cut to the full scope; (4) real deploys of the live income and reference services are accepted, in the order `pf-svc-user`, reference, income, stopping at the first failure. Criteria 4 and 5 reworded; effort estimate 3-4 days.

- 2026-12-25 (owner, conversation): the owner approved this brief, including Amendment 1 first cut as amended, and the recommendation ("Apruebo el brief y recomendacion"). Step 0b is done (see `recommendation.md` section 10). Effort estimate 3-4 days; Project Queue rank 16 (the Project wins).
- 2026-12-28 (main session): steps 1 to 6 done. Evidence in `plan.md` and `recommendation.md` sections 11 and 12; open follow-ups are listed in `plan.md` (the `pf-svc-user-deployer` binding removal was confirmed on 2026-12-28 as the owner's 2026-12-25 19:08:49Z change; the `pf-payroll` binding on the income deployer was resolved on 2026-12-28).

## Amendment 1 (2026-12-23; frozen 2026-12-25; gates product and technical done with conditions; approved by the owner 2026-12-25)

Trigger: `modules/pf-svc-user/THREAT-MODEL.md` gap K1, found while writing it for `IMP-063`. Reviews of 2026-12-23: `pf-agt-tech-lead` APPROVED WITH CONDITIONS and `pf-agt-product-owner` APPROVED WITH CONDITIONS for moving the first cut to Queue rank 16, directly after `IMP-059`. The owner kept one item with a first-cut marker (no split).

Evidence added: `pf-svc-user` does not verify in code that the caller is the proxy runtime identity. `api.py` `_user_id_header` only checks that `X-PF-User-ID` is a positive integer; `deactivate_self` trusts `X-PF-User-ID` and `X-PF-Auth-Time`; the introspection route accepts caller-supplied claims with no caller check; no middleware, `Authorization` handling or token verification exists in `src/user_service/`. Protection is Cloud Run IAM only. This breaks the root `AGENTS.md` rule "Trusted caller context" for a `pf-svc-*` backend. The introspection route is in scope together with `/me/deactivate`. Severity: impact High (irreversible self-deactivation of any user, including the owner), likelihood low today (invoke holders are the proxy, the service's own deployer and project-level roles); the marginal gain over deployers who can already deploy code is limited to diagnostic calls and a token with invoke but no deploy.

First cut (Queue rank 16; effort estimate 3-4 days): the in-code proxy-identity check in `pf-svc-user` for business routes and introspection, failing closed; application-level protection of `/me/deactivate`; narrower deployer IAM (revised 2026-12-25): no project-level `serviceAccountUser` for the `pf-svc-user`, `pf-svc-income` and `pf-svc-reference` deployers (actAs only on their own runtime service account, set on the service account resource). Removing project-level `run.admin` from `pf-svc-user-deployer` moved to the full scope on 2026-12-25 (owner decision 3). The full scope stays in the pre-allowlist package: option comparison (stricter invokers, verifiable user context, propagated token), `pf-svc-income`, `pf-svc-reference`, `pf-ops-billing`, and the `IMP-042` proxy notes. The first-cut criteria below replace criteria 2 and 4 for the first cut only; the full scope keeps all five.

First-cut acceptance criteria (the exact hosts and test names are fixed at the recommendation gate):

1. A `pf-svc-user` business route and the introspection route reject a non-proxy caller with 401 or 403 and change no state. Verify: a contract test in `modules/pf-svc-user/tests/contract/` sends forged `X-PF-User-*` headers with a non-proxy token.
2. The check fails closed: a missing credential rejects every protected route, and an empty or invalid proxy-identity constant (proxy email or token audience, both code constants in `pf-svc-user`, no environment variable) returns 503 `PROXY_IDENTITY_NOT_CONFIGURED` and rejects every protected route without calling the verifier. Verify: a contract test that monkeypatches the constant to empty or invalid.
3. `/me/deactivate` with a forged `X-PF-Auth-Time` from a non-proxy caller is rejected and the target user stays active. Verify: the test reads the user status after the request.
4. Deployer IAM is narrowed so a deployer cannot obtain the proxy identity through project-level `actAs`: project-level `roles/iam.serviceAccountUser` is removed from `pf-svc-user-deployer`, `pf-svc-income-deployer` and `pf-svc-reference-deployer`, after each is first given `actAs` on its own runtime service account (set on the service account resource), plus `roles/run.developer` on the `pf-svc-user` service and `roles/artifactregistry.writer` on the `pf-svc-user` repository. Project-level `run.admin` stays for all deployers (the `pf-svc-user-deployer` removal moved to the full scope, owner decision 2026-12-25). Accepted residuals, dated 2026-12-25, to be carried into `THREAT-MODEL.md` later: (a) any principal holding `run.services.update` on `pf-svc-user` or the proxy plus `actAs` on any service account (today the other four deployers, and `github-actions-deployer` if it holds `actAs` anywhere, unknown) can replace that service's code and so bypass the in-code check (inference, not demonstrated); (b) `pf-svc-reference-deployer` holds project-level `secretmanager.admin`, so it can read the `pf-svc-user` database URL and write `USR_` tables directly, including irreversible deactivation, bypassing the API and criterion 3 (inference, not demonstrated). Verify: the step 0 and step 0b read-only listings before and after; one proof deploy of each narrowed deployer by `workflow_dispatch` on unchanged `main`; observable post-state, repeated after the deploys: the proxy runtime service account policy lists only the proxy deployer and the Google-managed agent for `serviceAccountUser`, and no project-level `serviceAccountUser` remains for the three deployers. Side benefit: the deployers can no longer act as the identity-outbox job runtime service account. Rollback is the targeted re-add of the exact removed (member, role) pairs; the etag snapshot is evidence only.
5. The proxy still works end to end. Verify (deployed smoke, run right after the deploy and before any IAM change): positive, the owner calls `GET /user/workspaces` through the API Gateway with an Identity Platform token and the API key and expects 200, and also proves that the proxy introspection call and `X-Request-ID` still work (`GET /me` does not exist); negative, a direct call to the `pf-svc-user` Cloud Run URL with an identity that holds `run.invoker` (for example `pf-svc-user-deployer`), to a business route and to `/internal/v1/identity/introspect`, expects the application's 403 `CALLER_NOT_PERMITTED` and not the IAM 403, authorized as an operator diagnostic; never probe `/me/deactivate` directly. The deployers' invoke on `/health` stays as a documented exception, and the first cut removes no invoke binding (the negative call must run before any future invoke removal, because it needs an identity that holds invoke). Record both in the plan.
6. Documentation matches: `modules/pf-svc-user/docs/api.md` states the in-code caller check, the header and the codes (it has no "Known gaps" section); only `THREAT-MODEL.md` drops K1 from "Known gaps"; `check_docs` reports 0 findings.
7. `pf-agt-sec-reviewer` runs on the diff and reads both `THREAT-MODEL.md` files from the base commit; its verdict is recorded in the plan change log (this is the first real run of that step and closes criterion 5 of `IMP-063`).

Conditions from the reviews: amend and pass the three gates before implementation; order proxy first, then `pf-svc-user`; a wrong check fails closed for every user, so the deployed smoke test is required and the rollback is a revert of the `pf-svc-user` change; never in parallel with `IMP-059` (`pf-base`), `IMP-031` (`pf-svc-user` `api.py`) or the `IMP-025` first slice (`pf-svc-common` deploy workflow and deployer roles); the owner confirms whether any identity outside this brief (for example the `IMP-055` operator service account) holds invoke on `pf-svc-user` (answered 2026-12-25: none, only the proxy and the service's own deployer); update the Project, the roadmap and the backlog together.
