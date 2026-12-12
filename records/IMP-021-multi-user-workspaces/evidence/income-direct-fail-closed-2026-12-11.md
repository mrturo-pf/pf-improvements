# Income direct fail-closed verification

Date: 2026-12-11
Scope: authorized operator diagnostics against the private `pf-svc-income` service after the
fail-closed user-context middleware (`pf-svc-income` PR #66) was deployed.

This artifact contains no credentials, tokens, identity data, or payloads. The service URL is
intentionally not recorded. Under the ecosystem rule, direct Cloud Run access is restricted to
the gateway/proxy path and explicitly authorized operator diagnostics; this was the latter.

## Method

The operator's own identity token was used, sent to the private service. Every request was
read-only and chosen so that it cannot return user data: none combined a valid user id with an
`ACTIVE` status. The token was never printed or stored. A fixed canonical `X-Request-ID` was
supplied to check correlation.

## Results (revision `00080`)

| Request | Result |
| --- | --- |
| `GET /health` (public) | `200`, liveness body, a generated request id |
| `GET /payroll`, no user headers | `401` `USER_CONTEXT_REQUIRED`, supplied request id echoed |
| `GET /payroll`, user id present, status `DISABLED` | `403` `USER_DISABLED`, supplied request id echoed |
| `GET /payroll`, user id present, no status | `401` `USER_CONTEXT_REQUIRED`, request id echoed |
| `GET /payroll`, user id `0`, status `ACTIVE` | `401` `USER_CONTEXT_REQUIRED`, request id echoed |
| `GET /payroll/spreadsheet/template`, no headers | `401` `USER_CONTEXT_REQUIRED` |
| `GET` of an unknown path, no headers | `401` `USER_CONTEXT_REQUIRED` |

This matches the middleware contract: a missing, malformed, or duplicated user id and a missing
or duplicated status return `401`; a status other than `ACTIVE` returns `403`; only `/health` and
the documentation routes are public; unknown paths do not fall through to `404`.

## Notes

- An earlier attempt on the same day failed to obtain a token because the `--audiences` option of
  `gcloud auth print-identity-token` is only valid for service-account credentials; it was not a
  permission problem. The operator account can invoke the service.
- This closes the gap recorded in `income-ownership-enforcement-2026-12-11.md` ("Not verified":
  direct request without user headers).
- Authenticated requests with an `ACTIVE` context through the gateway were verified separately
  with a user token (`reference` and `user` returned `200`; the first `income` request exceeded
  the gateway deadline on a cold start while the proxy and income both answered `200`).
