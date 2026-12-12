# Ordered end-to-end run evidence

Date: 2026-12-11 (UTC timestamps below fall on 2026-12-12)
Scope: integration, API, Postman, health, and rollback checks in dependency order, plus the
gateway deadline defect this run exposed.

This artifact contains no credentials, tokens, identity data, or payloads. Service URLs are
not recorded. Authenticated requests used the operator's own identity and read only that
user's own data.

## Result

Passed after two defects were found and fixed: the gateway had no backend deadline, and the
Postman collection still requested backend health that the gateway no longer publishes.

## Run, in dependency order

| Step | Check | Result |
| --- | --- | --- |
| 1 | CI on `main` of `pf-db`, `pf-svc-reference`, `pf-svc-income`, `pf-svc-user`, `pf-svc-gateway-proxy`, `pf-postman` | Green |
| 2 | `pf-db`: identifier policy, documentation links, migration chain 0001 to 0030 | 84 identifiers valid, 0 documentation findings, 30 migrations |
| 3 | Migration rollback on a disposable PostgreSQL 16: `upgrade head`, `downgrade -1` (0030 to 0029), `upgrade head` | Passed; `uq_usr_invitation_pending` present afterwards; container removed |
| 4 | Service test suites on `main` | `pf-svc-reference` 293, `pf-svc-income` 695, `pf-svc-user` 122, `pf-svc-gateway-proxy` 11 passed (2 deployed-integration tests skipped by decision) |
| 5 | OpenAPI to Postman coverage (snapshots generated from the apps) | income expected 27 / Postman 29, reference expected 19 / Postman 22, exit 0 |
| 6 | Health | Gateway `/health` returns `200`; all four services run native HTTP startup and liveness probes |
| 7 | Rollback readiness | Every service has its previous revision available; the previous gateway configs are retained |
| 8 | Read-only Postman smoke against the GCP gateway with a user token | `RESULT: PASSED`: 23 of 23 requests, 126 assertions, 0 failures |

## Defects found by the run

### 1. The gateway had no backend deadline (`pf-svc-common` PR #80)

Comparing the five API configs of gateway `pf-svc`, the first (`20261129`) set `deadline: 30` on
45 operations. Every config created from `20261203` onward, including the active one, set none,
so API Gateway applied its short default (about 15 seconds). With scale-to-zero, the first
request after an idle period starts the proxy and the backend in sequence, so it returned `504`
even though both services answered `200`. The checked-in route map still carried the deadline until
the synchronization with the live configuration (`pf-svc-common` PR #79) carried the loss into the
repository; that synchronization did not isolate the deadline as a difference.

Fix: `deadline: 60.0` on every operation and `300.0` on `POST /reference/sync`. The new config
`full-proxy-pf-svc-api-20261212-deadline` was created from the merged file (it differs from the
previous live config only in the deadline: 0 other differences across 57 operations) with the same
backend service account, and the gateway was pointed at it. The previous config remains for
rollback.

Verification of the fix, from Cloud Logging after the next smoke run: services had just started
new instances (startup probes succeeded between 02:25 and 02:32 UTC), and the proxy answered a
cold `GET /reference/monetary-units` in 22.6 s and a cold `GET /income/reference-data/pension-institutions`
in 21.3 s. Both exceed the old default and both returned `200` to the client on the first attempt.
Before the fix those cases returned `504`.

### 2. Postman requested backend health that the gateway does not publish (`pf-postman` PR #33)

The collection's `pf-svc-reference / Health` and `pf-svc-income / Health` use
`{{...-url}}/health`, which in the GCP environment point at the gateway. After
`/reference/health` and `/income/health` were removed from the gateway, they returned `404` and the
smoke, which stops at the first failure, ran 7 of 24 requests. A prior check for references to those
paths searched the literal path and missed the variable form.

Fix: a keyless `pf-svc-gateway-proxy / Health` request, and the smoke runner selects Health
requests by target (gateway liveness for GCP, 23 requests; backend health for loopback, 24).

## Invalid attempts, recorded for honesty

- The first smoke attempt executed 0 requests: the collection pre-request script only accepts a
  token whose expiry is in the future, and the helper did not set it. Newman exits 0 in that case.
- The second stopped after the first request with a `504` (the missing deadline).
- The helper's verdict initially ignored failed assertions; it now fails on any failed request,
  test script, or assertion and on any run that executes fewer requests than selected.

None of these attempts is counted as a pass.

## Scope and limits

- The smoke runs only the generated read-only subset (GET, HEAD, OPTIONS), excludes `pf-sheets`, and
  uses the operator's own user; it does not exercise mutations or other users.
- The two backend Health requests are excluded for the gateway target by design.
- Rollback was verified for readiness and, for the database, by an actual downgrade and upgrade on a
  disposable database; no production traffic move or gateway rollback was exercised. The legacy
  income rollback is N/A (the legacy path was retired).
- The authenticated deployed first-login and disabled-user integration remains deferred by owner
  decision.

## Remaining follow-ups (outside this check)

- Top-level ordering of the Postman collection (`pf-svc-reference` precedes `pf-sheets`).
- Retire `pf-svc-api-key` and the stale `X-API-Key` description in the Postman assets.
- Measure the cold start of `pf-svc-income` and decide whether the startup probe period needs tuning.
