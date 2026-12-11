# Recommendation: pf-svc-user request correlation and membership authorization

Date: 2026-12-11

Status: proposed; owner decision pending

Level: M

Related artifacts: [investigation](investigation.md) · [plan](plan.md)

Bring `pf-svc-user` into the ecosystem `X-Request-ID` contract, let non-administrator
members leave a workspace, and return one status code for
`WORKSPACE_ADMIN_REQUIRED`.

## Design

### 1. Request correlation (no decision required)

Adopt the existing contract unchanged, following the IMP-015 reference implementation:

- preserve a valid canonical UUIDv4 and normalize uppercase input;
- generate one when the header is absent;
- reject malformed, oversized, comma-separated or duplicate values with `400`;
- echo the effective ID on every response, including errors and unhandled `500`s;
- bind it as `request_id` in structured logs and clear it after each request;
- propagate it unchanged on any outbound call or retry the service makes (for example
  to Identity Platform);
- do not create a parallel correlation header.

Implement it as one middleware module in `pf-svc-user`, mirroring
`request_correlation.py` in `pf-svc-reference` and `pf-svc-income`. Do not copy
service-specific behavior; keep the contract identical.

### 2. `leave` for non-administrators (owner confirmation required)

Proposed: any active member may leave.

- Add a member-locking helper that verifies membership but not administration, and use
  it for `leave`. Keep `_locked_members` for the administrator-only operations.
- Keep the existing outcomes: archive when the caller is the sole member; reject with
  `WORKSPACE_ADMIN_TRANSFER_REQUIRED` when the caller is the last administrator;
  otherwise clear the flag and set `left_at`.
- A caller who is not a member still receives `404 WORKSPACE_NOT_FOUND`.

### 3. One status for `WORKSPACE_ADMIN_REQUIRED` (owner decision required)

Proposed: `403` on every route.

- It is an authorization failure, and `403` already applies to archive, members and
  promote.
- Keep `409` for state conflicts: `WORKSPACE_ADMIN_TRANSFER_REQUIRED` and
  `WORKSPACE_LAST_MEMBER`.
- Make the status depend on the error code, not on the route, so the mapping cannot
  drift again.

This changes the documented status for demote and remove. It is a contract change in
`docs/api.md`, and it must be announced to consumers.

## Alternatives considered

- **Return `409` everywhere.** Rejected: it hides an authorization failure behind a
  state-conflict code and would change three routes that are already `403`.
- **Keep leave admin-only.** Rejected unless the owner states it is intended: it blocks
  the normal member exit path and makes the sole-member and last-administrator rules
  unreachable for plain members.
- **Rely on the gateway for correlation.** Rejected: the shared rule applies to every
  `pf-svc-*` backend, and direct operator calls and service logs need the ID too.

## Contracts and documentation

- Update `docs/api.md` in `pf-svc-user`: header contract, `400` correlation responses,
  the `leave` rules, and the unified status.
- Update `modules/pf-svc-user/docs/test-matrix.md` for the new cases.
- Update `pf-postman` only if a request there asserts the old status codes or the
  `leave` result.
- No schema change and no `pf-db` migration.

## Rollout and rollback

Ship the correlation middleware first; it is additive. Ship the authorization changes
as a separate change so each can be reverted alone. Rollback is a revert and redeploy
of the affected change. Keep the manual production approval gate.

## Cost and operational impact

No cloud cost and no new infrastructure.

## Acceptance criteria

1. Every `pf-svc-user` response carries an effective `X-Request-ID`, and logs carry
   `request_id`.
2. Invalid correlation headers return `400` with the stable error body.
3. A non-administrator member can leave; the sole-member and last-administrator rules
   still hold.
4. `WORKSPACE_ADMIN_REQUIRED` returns one status on every route.
5. `docs/api.md` matches `GET /openapi.json`.
