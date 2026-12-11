# Investigation: pf-svc-user request correlation and membership authorization

Date: 2026-12-11

Status: findings confirmed; owner decision pending

Level: M

Related artifacts: [recommendation](recommendation.md) · [plan](plan.md)

Coordination: [pf-base#57](https://github.com/mrturo-pf/pf-base/issues/57)

Discovered in: IMP-031 phase 1, `pf-svc-user` `docs/api.md` rewrite
([pf-svc-user#20](https://github.com/mrturo-pf/pf-svc-user/pull/20)).

All paths are relative to the `pf-svc-user` repository, checked at `main`
(`df92840`).

## Scope

Two defects in `pf-svc-user` found while documenting its API:

1. The service does not implement the ecosystem `X-Request-ID` backend contract.
2. Workspace-administrator authorization is inconsistent across routes.

## Findings

### 1. No `X-Request-ID` handling in the service

- `src/user_service/` contains no request-ID validation, generation, echo, structured
  log binding, or propagation. A search for `request_id` and `X-Request-ID` in `src/`
  finds only unrelated `request.identity_uid` references.
- The root `AGENTS.md` shared rule requires every `pf-svc-*` backend to preserve a
  valid canonical UUIDv4, generate one when absent, reject malformed, oversized or
  duplicate values with `400`, echo it, bind it as `request_id` in logs, and propagate
  it unchanged across backend calls and retries.
- `pf-svc-gateway-proxy` handles the header today, so requests through the gateway are
  correlated up to the proxy. The service itself neither validates nor echoes it, and
  it cannot join its own logs to a request.
- Reference implementations exist in
  `pf-svc-reference/src/rates/interfaces/api/request_correlation.py` and
  `pf-svc-income/src/payroll/interfaces/api/request_correlation.py` (IMP-015).
- `docs/api.md` already states that the service source contains no handling.

### 2. `POST /workspaces/{id}/members/leave` requires an administrator

- `leave` (`src/user_service/persistence.py`) calls `_locked_members`.
- `_locked_members` raises `PermissionError("WORKSPACE_ADMIN_REQUIRED")` when the
  caller is not an administrator.
- A non-administrator member therefore cannot leave and receives
  `409 WORKSPACE_ADMIN_REQUIRED`. The method's own rules (archive when sole member,
  require admin transfer for the last administrator, otherwise clear the flag and set
  `left_at`) only make sense for a caller who may be a plain member.
- Whether this is intended is unconfirmed. The behavior looks like a defect, because a
  member is normally allowed to leave a workspace.

### 3. `WORKSPACE_ADMIN_REQUIRED` maps to two status codes

| Route | Status for `WORKSPACE_ADMIN_REQUIRED` |
| --- | --- |
| `PATCH /workspaces/{id}/archive` | `403` |
| `GET /workspaces/{id}/members` | `403` |
| `POST .../members/{target}/promote` | `403` |
| `POST .../members/{target}/demote` | `409` |
| `DELETE .../members/{target}` | `409` |
| `POST .../members/leave` | `409` |

The cause is in `src/user_service/api.py`: every `PermissionError` handler picks its
own status. The `409` handlers also carry state conflicts
(`WORKSPACE_ADMIN_TRANSFER_REQUIRED`, `WORKSPACE_LAST_MEMBER`), which are legitimately
`409`. `docs/api.md` documents the split but does not justify it.

## Impact

- Observability: `pf-svc-user` is the only backend outside the correlation contract,
  so incidents that reach it cannot be joined by `request_id`.
- Functional: non-administrators cannot leave a workspace.
- Contract: clients must special-case the same error code by route.

## Open decisions

- [ ] Confirm the intended `leave` semantics for non-administrator members.
- [ ] Choose the single status for `WORKSPACE_ADMIN_REQUIRED` (`403` or `409`).
- [ ] Confirm that no consumer depends on the current `409` for demote, remove or leave.

## Conclusion

Findings 1 to 3 are confirmed against the current source. The `X-Request-ID` work is
mandatory under the root shared rules and needs no decision. Findings 2 and 3 need the
owner to confirm the intended behavior before implementation.
