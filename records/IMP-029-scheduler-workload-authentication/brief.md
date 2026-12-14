# Brief: scheduler workload authentication

Date: 2026-12-05

Revised: 2026-12-12 (intake review by product review and technical review; owner decisions recorded)

Status: approved by the owner on 2026-12-12 (brief only; the recommendation still needs its product and technical gates)

Level: L

Type: security / api/contract / operations

Scope: define one workload-principal and scope contract for the PF backends (Phase A), and use it to authenticate the scheduled call from `gcp-scheduler-runner` through `pf-svc-gateway-proxy` to `POST /reference/sync` without impersonating a PF user (Phase B).

## Trigger and observed failure

A scheduled execution reported the following sanitized event:

```text
POST https://pf-svc-88uq0qjn.uc.gateway.dev/reference/sync
HTTP 401
{"detail":"Invalid user authentication."}
attempts=3
observed_at=2026-12-05T04:32:49Z
```

The timestamp and URL identify the operational symptom; no credential, token, raw payload, or personal data is stored here. Reference data (exchange rates, UF/UTM/IPC, tax brackets) is probably stale since then; roadmap order 0 measures it.

## Objective

Provide a first-class workload identity for scheduled operations. A scheduler-triggered sync is authorized as an approved application principal, scoped to the exact maintenance operation, and needs no human Identity Platform JWT and no user/workspace assignment of reference data. The same contract is consumed by `IMP-045` and `IMP-046`; neither defines a principal or scope of its own.

## Phases

- **Phase A, contract (roadmap order 1, no code):** principal types, workload identities by role name, scope catalog with exact routes, deny-by-default policy schema, explicit denial of income/user/workspace routes, trusted proxy-to-reference context, runner outbound token configuration.
- **Phase B, implementation (roadmap order 3):** proxy workload branch with an empty policy, reference enforcement on `/sync` (documentation only, option (b) decided), runner token minting, a separate proxy PR that enables the allowlist, Postman negative cases and docs.

## Non-objectives

- No change to what users can reach: `IMP-029` is additive and `IMP-046` removes user write access.
- No `pf-sheets` change or `reference.export` enforcement (`IMP-045`).
- No API Gateway route-map change (anything that needs one waits for `IMP-043`).
- No non-production environment, no API key, no synthetic user, no new product-facing CLI.

## Affected repositories

- `pf-svc-gateway-proxy` (verification and policy)
- `pf-svc-reference` (documentation only; option (b) decided)
- `gcp-scheduler-runner` (external dependency, outside `modules/`; see governance below)
- `pf-postman` (negative cases)
- `pf-base` root `AGENTS.md` (short trusted-context rule and the runner entry)

No `pf-svc-common`, `pf-db`, or `pf-sheets` change. IAM: an allowlist entry and a dedicated runner runtime service account; the runner account gets no grant and its deployer gets one narrow `actAs` on that account (owner decision 2).

## Owner decisions (2026-12-12)

1. Reference: option (b), decided 2026-12-12 after the design step showed option (a) is not small (it changes the shared deploy workflow and rests on an unverified Cloud Run behavior). Reference enforces nothing in this item; the IAM-only boundary is documented as residual risk owned by `IMP-046`, on the condition that only the proxy and income runtime service accounts hold `run.invoker` on reference. A header-presence check alone is never acceptable.
2. Runner: a dedicated runtime service account is created with one narrow `actAs` grant for its deployer (an exception to "no new grant"); it is documented as an external dependency in the root repository map with minimal rules (token only for configured PF endpoints, named runtime service account, no retries on 401/403); no `AGENTS.md` or move into `modules/` in this item. Branch protection and required checks are confirmed before the runner changes.
3. The runner's long-lived deploy JSON key is a follow-up (`IMP-025`), not a blocker; it must be closed before the user allowlist widens.
4. Rollback operator is the owner, in a low-use window; the plan names the previous Cloud Run revision and the exact command.
5. Project queue rank: Phase A at order 1, Phase B at order 3 (the Project is updated by the owner's command; it is not done yet).

## Acceptance criteria

Phase A, contract:

- A1. One contract section in this record lists the principal types, each workload principal by role name, each scope with its exact routes (including every `/reference/exports/*` route under `reference.export`), the deny-by-default rule, the `401`/`403` shapes, and the explicit denial of income, user, and workspace routes.
- A2. The `IMP-045` and `IMP-046` briefs cite that section.
- A3. The contract states that `IMP-029` leaves user access to reference routes unchanged and that `IMP-046` owns any change to it.
- A4. The contract fixes the verification rules: exclusive classification by token issuer, a dedicated workload audience that differs from every Cloud Run URL, `email_verified`, an allowlist by service-account email and unique ID, the gateway service account excluded, exact method and path matching.
- A5. The runner `/sync` timeout is set from a measured or estimated worst case, at or below 300 s.

Phase B, implementation:

- B1. After the proxy deploy with an empty policy, the owner signs in and an income read and a reference read succeed, a call with no token returns `401`, and a workload token returns `403`; sanitized result on the Issue.
- B2. One manual runner execution and the next scheduled run succeed through the gateway, and a reference read shows data for the run day.
- B3. No data gap: a sanitized read-only count of missing dates per series from the last successful sync to today, before and after the run, shows none missing (or lists the dates and how they are filled). A `200` alone does not prove this.
- B4. A local negative matrix passes: missing, malformed, expired, wrong-audience, wrong-issuer, unknown-principal, insufficient-scope, a gateway-style token in `Authorization`, path-normalization bypasses, caller-supplied principal headers, a workload calling income or user routes, a valid workload, and a valid user. Introspection call count is asserted as zero on the workload path.
- B5. Workload requests carry no user headers, trigger no introspection, and leave the `USR_` record count unchanged.
- B6. Two consecutive syncs, including retries, leave no duplicate reference rows and the same values.
- B7. No static credential in configuration or git; sampled runner and proxy logs show principal type, operation, request ID, and status but no token value.
- B8. Rollback is proven once: reverting the enabling PR (or shifting to the named revision) denies the next workload call, and re-enabling restores success.
- B9. The reference `docs/api.md`, proxy docs, runner README, and Postman contract describe the workload path; none of them presents `X-API-Key` as valid. Negative cases are covered by automated tests, not Postman requests (owner decision of 2026-12-14, per the `pf-postman` invariant).

## Queue placement

Roadmap order 1 for Phase A and order 3 for Phase B, with `IMP-042` merged before Phase B touches `_user_context`. The Project remains the source of truth for the live rank; the rank is intentionally not duplicated as repository task state.
