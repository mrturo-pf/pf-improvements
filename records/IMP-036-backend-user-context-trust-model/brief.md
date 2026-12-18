# Brief: backend user-context trust model

Date: 2026-12-11

Status: proposed; authorization pending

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
