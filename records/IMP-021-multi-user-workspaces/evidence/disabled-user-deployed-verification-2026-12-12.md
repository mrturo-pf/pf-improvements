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
- The account's `USR_USER` row and its registration-allowlist entry remain; deactivation does not
  revoke the allowlist entry (by design, revoking it only blocks new registration). Removing the
  entry is a separate operation that needs explicit authorization.
