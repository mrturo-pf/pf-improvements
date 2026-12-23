# Brief: backend user-context trust model

Date: 2026-12-11

Status: proposed; authorization pending; first cut moved to Project Queue rank 16 on 2026-12-23 by the owner's order (see Amendment 1; the amended text still needs the product, technical and recommendation gates)

Level: L

Type: security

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

## Amendment 1 (2026-12-23, draft: freeze and gates pending)

Trigger: `modules/pf-svc-user/THREAT-MODEL.md` gap K1, found while writing it for `IMP-063`. Reviews of 2026-12-23: `pf-agt-tech-lead` APPROVED WITH CONDITIONS and `pf-agt-product-owner` APPROVED WITH CONDITIONS for moving the first cut to Queue rank 16, directly after `IMP-059`. The owner kept one item with a first-cut marker (no split).

Evidence added: `pf-svc-user` does not verify in code that the caller is the proxy runtime identity. `api.py` `_user_id_header` only checks that `X-PF-User-ID` is a positive integer; `deactivate_self` trusts `X-PF-User-ID` and `X-PF-Auth-Time`; the introspection route accepts caller-supplied claims with no caller check; no middleware, `Authorization` handling or token verification exists in `src/user_service/`. Protection is Cloud Run IAM only. This breaks the root `AGENTS.md` rule "Trusted caller context" for a `pf-svc-*` backend. The introspection route is in scope together with `/me/deactivate`. Severity: impact High (irreversible self-deactivation of any user, including the owner), likelihood low today (invoke holders are the proxy, the service's own deployer and project-level roles); the marginal gain over deployers who can already deploy code is limited to diagnostic calls and a token with invoke but no deploy.

First cut (Queue rank 16): the in-code proxy-identity check in `pf-svc-user` for business routes and introspection, failing closed; application-level protection of `/me/deactivate`; per-resource deployer roles. The full scope stays in the pre-allowlist package: option comparison (stricter invokers, verifiable user context, propagated token), `pf-svc-income`, `pf-svc-reference`, `pf-ops-billing`, and the `IMP-042` proxy notes. The first-cut criteria below replace criteria 2 and 4 for the first cut only; the full scope keeps all five.

First-cut acceptance criteria (the exact hosts and test names are fixed at the recommendation gate):

1. A `pf-svc-user` business route and the introspection route reject a non-proxy caller with 401 or 403 and change no state. Verify: a contract test in `modules/pf-svc-user/tests/contract/` sends forged `X-PF-User-*` headers with a non-proxy token.
2. The check fails closed: a missing credential or an unset proxy-identity configuration rejects every protected route. Verify: a contract test with the configuration empty.
3. `/me/deactivate` with a forged `X-PF-Auth-Time` from a non-proxy caller is rejected and the target user stays active. Verify: the test reads the user status after the request.
4. Per-resource deployer roles leave only the proxy identity (plus documented exceptions) able to invoke each backend. Verify: the owner lists the invoker bindings of each service (read-only) and records the result.
5. The proxy still works end to end. Verify: a deployed smoke test through the API Gateway, one authenticated `GET /me` as the owner expects 200, the same call with a direct non-proxy token expects 403; record both in the plan.
6. Documentation matches: `modules/pf-svc-user/docs/api.md` and `THREAT-MODEL.md` drop K1 from "Known gaps"; `check_docs` reports 0 findings.
7. `pf-agt-sec-reviewer` runs on the diff and reads both `THREAT-MODEL.md` files from the base commit; its verdict is recorded in the plan change log (this is the first real run of that step and closes criterion 5 of `IMP-063`).

Conditions from the reviews: amend and pass the three gates before implementation; order proxy first, then `pf-svc-user`; a wrong check fails closed for every user, so the deployed smoke test is required and the rollback is a revert of the `pf-svc-user` change; never in parallel with `IMP-059` (`pf-base`), `IMP-031` (`pf-svc-user` `api.py`) or the `IMP-025` first slice (`pf-svc-common` deploy workflow and deployer roles); the owner confirms whether any identity outside this brief (for example the `IMP-055` operator service account) holds invoke on `pf-svc-user`; update the Project, the roadmap and the backlog together.
