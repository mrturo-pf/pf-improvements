# Brief: global reference write authorization

Date: 2026-12-12

Status: proposed; authorization pending

Level: L

Type: security

Scope: Restrict writes to global reference data to an authorized operator or workload principal, so an ordinary active user cannot change exchange rates, economic indices, or tax brackets.

## Objective

Make global reference-data writes (the refresh, sync, and export operations) require an approved principal and scope instead of any active user, consistent with the `IMP-021` rule that an authenticated user must not change global reference data.

## Non-objectives

- No change to read access to reference data.
- No per-user or per-workspace ownership of reference data.
- The principal model and scopes are defined by `IMP-029`; this item enforces them on the write routes. The contract is `records/IMP-029-scheduler-workload-authentication/contract.md`. `IMP-029` leaves user access to `/sync` unchanged, so this item removes user write access, and takes over reference enforcement: `IMP-029` chose option (b), so reference enforces nothing until this item.

## Affected repositories

`pf-svc-gateway-proxy`, `pf-svc-reference`, `pf-postman`.

## Current behavior

- **Verified in the code (read-only technical review, 2026-12-12):** the gateway exposes `POST /reference/exchange-rates/refresh` with a manual `value_clp` (`modules/pf-svc-reference/src/rates/interfaces/api/routes/exchange_rates.py:152-177`), and the economic-indices and income-tax-brackets refresh routes (`modules/pf-svc-common/gateway/openapi/pf-svc-gateway-proxy.json:869`, `:989`, `:1301`).
- Any user with status `ACTIVE` passes the proxy check (`modules/pf-svc-gateway-proxy/src/pf_svc_gateway_proxy/main.py:260-301`), so another active user could also trigger `/sync` or `/exports`, which write to the owner's Drive file.
- This contradicts `records/IMP-021-multi-user-workspaces/recommendation.md:26-29`.
- It does not matter while the owner is the only user. It blocks widening the allowlist.

## Constraints

- Designed together with `IMP-029` (the same authorization point); implemented after it.
- Fail closed: a missing or unrecognized principal must be denied.
- Load note from the bracket sync fix: with `lookback_days` up to 7300 on the user path, many years can be refetched in one `/sync`, and partly stored historical years are now refetched on every deep sync; consider this when designing the write scopes and any limit on the user-path window.
- Until this item lands, only the proxy and income runtime service accounts may hold `run.invoker` on `pf-svc-reference` (the `IMP-029` option (b) condition); it designs reference-side caller verification once for every global write route.
- The owner stays the only user for a while, so this is not urgent, but it is a prerequisite of `IMP-040`.

## Acceptance criteria

1. An authenticated `ACTIVE` user without the write scope receives a denial on every global reference write route.
2. The approved principal with the write scope can still run the maintenance operations.
3. Read routes behave as before.
4. `pf-svc-reference` `docs/api.md` and the Postman assets describe the new authorization and error contract.
