# IMP-056 step 7: first real apply of the route map (IMP-043 procedure), 2026-12-17

Sanitized evidence: commit, date and exit codes only. No configuration names, addresses or account values.

- Route map: `pf-svc-common` `main` at `e2bd6d8` (pull request 86), adds `POST /billing/reports/daily` (deadline 150 s).
- Applied by Claude Code with the owner's explicit instruction, from the owner's `gcloud` session, following `gateway/README.md` steps 0 to 7.

| Step | Result |
| --- | --- |
| 0 working tree is merged `main` | OK |
| 2 pre-check against the previous active configuration | exit 1, one line: `only-in-repo POST /billing/reports/daily` (the intended change) |
| 3 create the new configuration | created; state ACTIVE; about 2 min 44 s |
| 4 verify before switching | exit 0, `operations=58 differences=0`, service account matches the baseline |
| 5 `gateways update` | gateway UPDATING for about 4 minutes, then ACTIVE on the new configuration |
| 6 post-check | active configuration equals the new one; exit 0, `operations=58 differences=0` |
| 7 call the route through the gateway | HTTP 404 `Unknown backend service.` from the proxy (see below) |

Verified flags (remove the "unverified" marks): `api-configs create --openapi-spec --backend-auth-service-account`, `gateways update --api-config`, `gateways describe --format='value(apiConfig)'` and `value(state)`, and `api-configs describe --view=FULL --format=json` all work as written in the README.

Notes:
- The step 7 status is 404, not the 403 the plan expects: `BILLING_URL` is not set on the proxy yet, so the proxy answers 404 for the `billing` service. After `BILLING_URL` is set, the route must return 403 to every caller (no grant). Re-check then.
- `gateways update` takes minutes; a client timeout does not cancel it. Poll `value(state)` until ACTIVE.
- Not recorded here: the configuration quota and storage cost (not queried).
- Rollback files `$HOME/.pf-gateway-prev` and `$HOME/.pf-gateway-expected-sa` were written (mode 600) before the apply. The previous configuration was not deleted.

## Follow-up: BILLING_URL set and the proxy redeployed (2026-12-17)

- `BILLING_URL` set as a variable of the GitHub environment `GCP` of `pf-svc-gateway-proxy`; the proxy deployed from `main` at `e6066a8` with `workflow_dispatch` (tests and deploy succeeded).
- Step 7 re-run: `POST /billing/reports/daily` without a token returns 403 `Operation not permitted.`; with a non-valid bearer token also 403.
- The service policy of `pf-ops-billing` now has exactly one binding: `run.invoker` for the proxy runtime service account. No `allUsers` or `allAuthenticatedUsers`. This closes the open item of `iam-inventory-2026-12-17.md`.
