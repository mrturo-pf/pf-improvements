# Disabled-user deployed verification

Date: 2026-12-12 (times below are UTC)
Scope: the authenticated deployed disabled-user check that IMP-021 had deferred, executed with the
production test identity through the public gateway.

This artifact contains no credentials, tokens, email addresses, or identity identifiers. Only HTTP
status codes, correlation ids, and timings are recorded.

## Why this account

The check needs an identity that is not the legacy owner and can be disabled. The production test
identity (allowlisted, with a `USR_USER` row, used for the 2026-12-05 workspace validation) was
chosen by the owner. Self-deactivation is irreversible: there is no reactivation endpoint.

## Safeguards used

The helper refused to act unless the account typed by the operator matched the account in the
token, the sign-in was less than 4 minutes old (the service requires less than 5 minutes), the
email was verified, and the confirmation word was given. The safeguards were first exercised offline
with eight synthetic cases (wrong account, old sign-in, unverified email, token about to expire, wrong
confirmation word, and not a token). The token and the email claim were never printed or stored.

## Result

| Step | Request | Result | Correlation id |
| --- | --- | --- | --- |
| Before | `GET /user/workspaces` | `200` | `9fceb16d-2567-475d-a000-a797b698639d` |
| Deactivate | `POST /user/me/deactivate` with the explicit confirmation | `204` | `b2b169fd-42f4-4fc0-8a93-456d1689f2a7` |
| After (75 s later, same token) | `GET /user/workspaces` | `403` | `ebce25c5-31c5-4c68-9912-3edfcb7ffe8e` |
| After (same token) | `GET /income/payroll` | `403` | `dd3b23c9-2181-45a3-af47-ec8d195f80a5` |

Cloud Logging corroborates the sequence: the proxy recorded `200` at 02:57:46, `204` at 02:58:00,
and `403` at 02:59:17 for the user route and 02:59:18 for the income route (35 ms). The income
service received no request at all between 02:58:00 and 03:02:00, so the disabled identity was
rejected at the proxy before any backend was reached.

## What this shows and does not show

- It shows the deployed chain (API Gateway, proxy introspection, `pf-svc-user`, database status)
  rejecting a disabled account before forwarding, on a user route and on a business route, within the
  75-second window that includes the proxy's status cache (at most 60 seconds).
- It was run with one account, once. The exact moment access stops inside the 60-second cache window
  was not measured.
- The outbox Job ran every minute after the deactivation and completed each batch with exit code 0,
  but its completion event carries no counts, so the Identity Platform disable and refresh-token
  revocation were not individually confirmed.
- The first-login scenario was not exercised; it remains deferred (IMP-039).
- The account's `USR_USER` row remains (status `DISABLED`). Deactivation does not revoke the
  registration-allowlist entry (by design, revoking it only blocks new registration); the entry was
  revoked afterwards, see the next section.

## Allowlist revocation (2026-12-12)

The owner asked for the test identity's allowlist entry to be revoked, which the brief requires
(registration stays closed and the allowlist holds only the legacy owner). The application has no
revocation endpoint and its runtime role has read-only access to the table, so it was done as an
authorized operator write to the production database (Neon) through the project connector.

- Read-only checks first, returning counts only: two allowlist entries (both active), two users
  (one `ACTIVE`, one `DISABLED`), and exactly one allowlist entry belonging to the `DISABLED` user.
  The table constraint `ck_usr_allowlist_revocation` requires `is_active = false` together with a
  non-null `revoked_at`.
- One transaction updated only the entry whose normalized email belongs to a `DISABLED` user
  (selected by that join, so no email value was sent or recorded), setting `is_active = false` and
  `revoked_at = now()`. It affected exactly one row.
- Read-back in the same transaction: allowlist total 2, active 1, revoked 1; users 1 active and 1
  disabled, unchanged; the active user's entry is still active (the legacy owner).

Effect: the production allowlist now has a single active entry, the legacy owner, as the brief
requires. The revoked entry blocks only new registration of that email; the disabled `USR_USER` row
stays for audit and is never deleted. Rollback would set `is_active = true` and `revoked_at = NULL`
for that entry, but the account is also disabled in PF and its Identity Platform disable was queued,
so re-enabling it would additionally need a reactivation flow that does not exist.

## Migration 0030 read back from Neon

In the same read-only session the production database reported `alembic_version` `0030`, the partial
unique index `uq_usr_invitation_pending` present on `"USR_WORKSPACE_INVITATION"`, and the old table-wide
`uq_usr_invitation_target` absent. This closes the "not read back from Neon" gap recorded in
`lifecycle-tests-and-defects-2026-12-11.md`.
