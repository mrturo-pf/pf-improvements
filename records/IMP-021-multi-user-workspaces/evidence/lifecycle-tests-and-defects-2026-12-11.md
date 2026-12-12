# Lifecycle tests and defects evidence

Date: 2026-12-11
Scope: `pf-svc-user` lifecycle test coverage, the four defects it found, and their rollout.

This artifact contains no credentials, tokens, identity data, or payloads.

## Coverage added (`pf-svc-user` PR #30)

Real-PostgreSQL tests against a disposable database built from the `pf-db` migrations:
112 passed, 4 strict `xfail`, 0 skipped, 100% coverage at that point.

- Emergency disable: eight rejected-map cases (empty, missing entry for either workspace,
  disabled, non-member, departed, unknown, and cross-workspace successor). Each asserts the
  stable error and that the committed state equals the pre-call snapshot (target still
  `ACTIVE`, no outbox rows, administrator flags and `left_at` unchanged, nothing archived,
  invariants hold). Also: entries for unaffected workspaces, distinct and repeated successors,
  idempotency. An "ambiguous" map is not representable because the map is `dict[int, int]`.
- Zero workspaces and six workspaces; sole member/administrator and several administrators,
  with the stable errors `WORKSPACE_LAST_MEMBER` and `WORKSPACE_ADMIN_TRANSFER_REQUIRED`.
- Invitations: 7-day expiry (the date is moved in the database, no sleeping), expired token
  rejected with no membership, archived-workspace rejection, single use.

## Defects found and fixed

| # | Defect | Fix |
| --- | --- | --- |
| 1 | The disabled target could be named as its own successor, leaving a workspace with active members and no administrator | `pf-svc-user` PR #31: rejected with `SUCCESSOR_IS_TARGET` |
| 2 | Expired invitations were rejected but never marked `EXPIRED` | PR #31: marked and committed before the same generic not-found error |
| 3 | Archiving a workspace did not revoke its `PENDING` invitations | PR #31: revoked in the same transaction |
| 4 | Re-inviting an email failed with a 500: migration 0026 made `(workspace_id, normalized_email)` unique across all statuses, while the design says at most one pending | `pf-db` PR #54 (migration 0030, partial unique index on `PENDING`) and PR #31 (`create` locks the workspace, marks expired pending rows `EXPIRED`, supersedes a valid pending one as `REVOKED`) |

The re-invite rule that supersedes a still-valid pending invitation was an owner decision
(not specified by the original design): the old token dies and at most one `PENDING` exists.
Six concurrent creates for the same pair leave exactly one `PENDING` and five `REVOKED`.

## Rollout

- `pf-db` PR #54 merged; the `Deploy migrations to Neon` workflow (job `Apply migrations &
  seed database`) completed successfully at 00:45 UTC on 2026-12-12, before the service deploy.
  The CI job `Database migration validation` ran `alembic upgrade head` on a fresh PostgreSQL
  16 container for the same commit. Migration 0030 was also checked locally with
  downgrade/upgrade, the behavior cases (a second `PENDING` rejected; re-invite accepted after
  `EXPIRED`, `REVOKED`, and `ACCEPTED`; the same email in two workspaces allowed; token
  uniqueness kept), and a downgrade that aborts without deleting rows when duplicates exist.
- `pf-svc-user` PR #31 merged and deployed at 01:04 UTC: revision `00016` serves 100% of
  traffic and is `Ready`, with native HTTP startup and liveness probes, no warnings or errors in
  its logs, and the gateway returning `200` on `/health` and `401` on `/user/workspaces`
  without credentials.

## Process note

The first CI run of PR #31 failed on the `jscpd` duplicate-code gate for tests (threshold 0): the
new re-invite tests repeated one 13-line block three times. It was fixed by extracting a helper.
The implementing agent had run lint, mypy, and vulture but not the full `make check`.

## Not verified

- Migration 0030 was not read back from Neon when this was written (the evidence was the successful
  apply job ordered before the deploy). **Update (2026-12-12):** it was read back in production:
  `alembic_version` is `0030`, the partial index exists, and the old constraint is absent (see
  `disabled-user-deployed-verification-2026-12-12.md`).
- The new behavior (re-invite, expiry marking, revoke on archive) was not exercised in
  production; it needs user tokens and is covered by the automated tests only.
