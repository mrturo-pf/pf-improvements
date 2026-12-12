# Contract: workload principals and scopes (IMP-029 Phase A)

Date: 2026-12-12

Status: draft from `pf-thinker`; owner decisions O1-O6 recorded on 2026-12-12 (section 11); light product check passed with conditions; O7 (policy transport) confirmed by the owner on 2026-12-12. `IMP-045` and `IMP-046` consume it; neither defines its own principal or scope.

Decisions marked **[OWNER]** belong to the owner. Facts marked **[OP]** must be collected from GCP by the owner and recorded in sanitized form (this repository is public: no real emails, unique IDs, project numbers, or tokens). Facts marked *(inferred)* were not verified.

## 0. Baseline verified in code (2026-12-12)

- **Proxy.** One authentication path. `forward` (`main.py:260-348`) calls `_user_context` (`:88-220`), which reads `X-Forwarded-Authorization` then `Authorization` (`:92-94`) and verifies with `verify_firebase_token` (`:115-120`). The user cache is keyed by `sub`. Only `accept`, `content-type`, and `X-Request-ID` are forwarded (`:31`, `:223-242`), so a caller-supplied `X-PF-*` header never reaches a backend. The route accepts `OPTIONS` and `HEAD`. The backend call has a 300 s timeout.
- **Proxy deploy.** `gcloud run deploy --source=. ... --set-env-vars=...` (`.github/workflows/deploy.yml:67-82`), Cloud Run `--timeout=300`. The post-deploy check calls `/health` on the service URL (`:111-119`).
- **Route map** (`pf-svc-common/gateway/openapi/pf-svc-gateway-proxy.json`). Every proxy backend uses `jwt_audience` = the proxy URL. The deadline is 300 s on `POST /reference/sync` and 60 s elsewhere. `/reference/*` and `/income/*` have no `security`; `/user/*` uses `identity_platform`.
- **Reference.** No application authentication (routers wired without dependencies). `POST /sync` accepts `lookback_days` 1..7300 and `forward_days` 0..365; the monthly window and the tax-bracket years follow `lookback_days`, which contradicts `docs/api.md`. A startup sync runs by default.
- **Income to reference (direct).** Read routes only; income never calls `/sync`.
- **Runner.** Sends only the configured headers and follows redirects. It retries every error, including `4xx`, up to 3 attempts, and assumes an 1800 s budget although Cloud Scheduler allows 300 s per attempt. The PF endpoint is configured with `X-API-Key` and `timeout: 60`. Its deploy has no `--service-account`, so it probably runs as the default compute account *(inferred)*.

## 1. Principal types

| Type | Who | Credential | Classified by | Verified by |
| --- | --- | --- | --- | --- |
| `user` | A human signed in with Identity Platform | Identity Platform ID token | Not a workload token (default path) | Existing `_user_context`, unchanged |
| `workload` | An approved Google **service account** | Google-signed OIDC ID token for `WORKLOAD_AUDIENCE` | `iss` is `accounts.google.com` or `https://accounts.google.com`, and the token came from `X-Forwarded-Authorization` | New workload verifier (section 3) |

| Role name | Identity (placeholder) | Real values configured in | Scopes granted by IMP-029 |
| --- | --- | --- | --- |
| `scheduler-runner` | `<RUNNER_RUNTIME_SA>` email and unique ID (`sub`) | Proxy GitHub environment `GCP` variables (**[OP]**) | none at the first proxy deploy; `reference.sync` in the separate enabling PR |

Rules:

- A workload principal is a dedicated, user-managed service account. These can never be allowlisted: the proxy runtime service account, the gateway backend service account, any API Gateway service agent, any default compute service account, and any human account.
- The `scheduler-runner` account has no `run.invoker` grant and no income, user-service, database, or secret role; it needs no role to mint its own ID token.
- A workload has no `user_id`, no `workspace_id`, no PF user record, and no introspection.
- **A3.** `IMP-029` leaves user access to every reference route unchanged: `POST /reference/sync` stays reachable by an `ACTIVE` user. No route is workload-only. Any change to user access belongs to `IMP-046`.
- **For `IMP-045` (not decided here).** An Apps Script user token is a human Google token and is not a valid workload principal; `IMP-045` needs a service-account-issued token (for example IAM Credentials `generateIdToken` by impersonation, without a key).

## 2. Scope catalog

Methods and paths are as the proxy receives them (`/{service}/{path}`). `{job_id}` matches one segment `^[1-9][0-9]{0,18}$`; every other segment matches exactly.

| Scope | Method and path | Enabled by |
| --- | --- | --- |
| `reference.sync` | `POST /reference/sync` | **IMP-029** (enabling PR) |
| `reference.export` | `POST /reference/exports/financial-data` | IMP-045 |
| `reference.export` | `GET /reference/exports/jobs` | IMP-045 |
| `reference.export` | `GET /reference/exports/jobs/{job_id}` | IMP-045 |
| `reference.export` | `POST /reference/exports/jobs/stop` | IMP-045 |
| `reference.export` | `POST /reference/exports/jobs/{job_id}/stop` | IMP-045 |
| `reference.write` | `POST /reference/exchange-rates/refresh` | IMP-046 |
| `reference.write` | `POST /reference/economic-indices/refresh` | IMP-046 |
| `reference.write` | `POST /reference/income-tax-brackets/refresh` | IMP-046 |

- **Not in any scope (denied to workloads):** every `GET`/`POST` read route of exchange rates, economic indices, income tax brackets, and monetary units. A future item that needs workload reads adds a scope here.
- **Permanently denied to workloads:** every `/income/*` and `/user/*` route. The service check runs before route matching and the policy loader rejects any route whose service is not `reference`, so no policy can grant them.
- **`reference.sync` constraints:** empty query string; body empty or exactly `{}`. The workload therefore gets the defaults (`lookback_days` 365, `forward_days` 35). Backfills beyond the window stay a user (owner) operation until `IMP-046`.

## 3. Token verification (proxy)

Inside `forward`, after the existing request-ID, unknown-service, and `/user/internal/*` checks and **before** `_user_context`:

1. **Read the credential:** `X-Forwarded-Authorization` if present, else `Authorization` (unchanged); remember the source header.
2. **Classify (exclusive, no fallback).** A `Bearer` JWT from `X-Forwarded-Authorization` whose unverified `iss` is either Google form goes to the workload path (the unverified issuer only routes the token). Everything else goes to the user path, unchanged: no token, malformed, `securetoken` issuer, any other issuer, and any Google token found only in `Authorization`. A workload token that fails verification is never retried on the user path.
3. **Gateway-token trap.** When a caller sends no token, API Gateway puts its own Google token (audience = proxy URL) in `Authorization` and sends no `X-Forwarded-Authorization`. That token is never classified as workload; if it were, the audience check and the denylist would still reject it. *(Inferred, strongly: the gateway moves the caller's `Authorization` to `X-Forwarded-Authorization`; today's user path works because of it. If wrong, the workload fails closed.)*
4. **Verify:** `google.oauth2.id_token.verify_oauth2_token(token, request, audience=WORKLOAD_AUDIENCE)` (signature, `exp`/`iat`, `aud`, issuer), then require `email_verified is True`, `email` and `sub` present, and `(email, sub)` equal to one allowlisted principal.
5. **`WORKLOAD_AUDIENCE` rules:** non-empty, at most 256 characters, no whitespace or commas, not equal to any backend URL, `IDENTITY_PLATFORM_AUDIENCE`, any `*.run.app` URL, or the proxy `jwt_audience`. Suggested shape: a non-routed path on the gateway host. The value is **[OWNER]/[OP]** (O2).
6. **The workload path never** reads or writes `_user_context_cache`, never calls introspection, and never emits `X-PF-User-ID`, `X-PF-User-Status`, or `X-PF-Auth-Time`.

## 4. Policy

**Transport (owner-confirmed, O7):** grants and the route catalog live in a reviewed module in the proxy repository (`workload_policy.py`, a Python literal so packaging cannot omit it). Identities and the audience come from comma-free environment variables (`WORKLOAD_AUDIENCE`, one email and one subject variable per principal) set by `deploy.yml` from the GitHub `GCP` environment variables; the proxy and gateway service accounts for the denylist come from the existing workflow values. A JSON policy in `--set-env-vars` is rejected because that flag splits on commas; the alternatives move grants out of review, so reverting a PR would no longer be a rollback. Secret Manager is rejected: nothing here is secret and it adds cost.

Schema: `version`, `scopes` (routes with service, method, path, query and body constraints), `principals` (role name, email variable, subject variable, granted scopes; empty at the first deploy), and a code constant `ENABLED_SCOPES = {reference.sync}` that `IMP-045` and `IMP-046` extend with tests.

Loading and validation: lazy, once, never raising at import; **startup never fails**. The whole policy is invalid (all workloads denied, user path unaffected, error logged) when: the version or a scope is unknown, a scope is granted but not enabled, a route has a service other than `reference` or a method other than `GET`/`POST`, an identity variable is missing or malformed, an allowlisted email is on the denylist or the denylist variables are missing, or two principals share an email or subject. An empty grant list is valid and means deny. A missing or invalid `WORKLOAD_AUDIENCE` makes every workload token `401` and leaves the user path working.

Matching: deny by default; exact method (so `HEAD` and `OPTIONS` never match); the path is the **same string** used to build the backend target; no case folding, no trailing-slash tolerance, `//` is a different string; the raw request path must equal `/service/path` byte for byte, so any percent-encoding is denied; query and body constraints are checked on the bytes the proxy forwards.

| Case | Status | Body |
| --- | --- | --- |
| Workload token: bad signature, expired, wrong audience, missing `email_verified`/`email`/`sub`, or invalid `WORKLOAD_AUDIENCE` | `401` | `{"detail": "Invalid workload authentication."}` |
| Google certificate fetch or transport failure | `502` | `{"detail": "Workload authentication unavailable."}` |
| Verified token but unknown principal, scope not granted, service not `reference`, route not in catalog, constraint violated, encoded path, or empty/invalid policy | `403` | `{"detail": "Operation not permitted."}`, **identical in every case** (no allowlist enumeration) |
| Everything on the user path | unchanged | unchanged |

Logging: one `workload_auth_decision` event with principal type, role name or `unknown`, scope, service, method, path, an outcome (`allowed`, `denied`, `invalid_token`, `config_invalid`, `auth_unavailable`) and a reason code; for unknown principals only a boolean `email_is_service_account`. Never log the token, a raw header, the email of an unknown principal, or the body. The existing `proxy_request_*` events gain `principal_type`.

## 5. Trusted proxy-to-reference context

| Header | Value | Set by |
| --- | --- | --- |
| `X-PF-Principal-Type` | `workload` | Proxy only, workload path only |
| `X-PF-Principal` | Role name (never email or `sub`) | Proxy only, workload path only |
| `X-PF-Scope` | The matched scope | Proxy only, workload path only |

The proxy never forwards caller-supplied `X-PF-*` headers (a test asserts it for these names and for `X-PF-User-*`). The user path does not emit these headers in `IMP-029`. A request carries user headers or principal headers, never both. Backends must not make an authorization decision on these headers until they verify the caller is the proxy runtime identity (section 6); under option (b) reference ignores them.

## 6. Reference enforcement: options (decided: option (b), O1)

| | (a) Reference verifies the caller is the proxy service account, on `/sync` only | (b) IAM-only boundary as residual risk, moved to `IMP-046` |
| --- | --- | --- |
| Mechanism | A dependency on `/sync` that requires the bearer token's `email` to be the proxy runtime service account. Full verification works only if Cloud Run passes the token with its signature intact (unverified; Cloud Run may strip it, **[OP] 14**). A stronger variant has the proxy mint a second token for a reference audience. | Reference keeps no application authentication; its `docs/api.md` states the residual risk. |
| Income direct reads | Unaffected | Unaffected |
| Other repositories | `pf-svc-common` shared deploy workflow (new input plus a pin bump); the stronger variant also changes the proxy | none |
| Effort | about 1-1.5 days (about 2 for the stronger variant) | about 0.25 day (docs) |
| Gain | Narrows `/sync` from "any `run.invoker` holder" to "the proxy"; the refresh routes stay open to the same holders | none now |

Residual risk under (b): any principal with `run.invoker` on reference can call `POST /sync` directly with `lookback_days` up to 7300, bypassing the proxy policy. Impact: provider load and cost; the data comes from providers and upserts are idempotent; the same principals can already call the refresh routes. Owner: `IMP-046`, which designs reference-side caller verification once for every global write route. Until then only the proxy and income runtime service accounts may hold `run.invoker` on reference; any other holder found in the **[OP]** inventory is removed or documented.

Recommendation of `pf-thinker`: **(b)**. Option (a) is not small (a shared workflow every service deploys with), rests on an unverified Cloud Run behavior, and protects only the lowest-impact write route. A header-presence check is not an option under either choice. This contradicts the earlier "(a) if small" expectation only on the size estimate; the owner records the choice.

## 7. Runner outbound contract

Typed endpoint configuration replaces the static header; `auth` defaults to none:

```json
{"url": "https://<GATEWAY_HOST>/reference/sync", "method": "POST",
 "auth": {"type": "google_oidc", "audience": "${PF_WORKLOAD_AUDIENCE}"},
 "timeout": 270, "max_attempts": 1}
```

- **Token only for configured PF endpoints:** `google_oidc` is allowed only for an `https` URL whose host is in `WORKLOAD_TOKEN_HOSTS`; endpoints without `auth` (such as the non-PF endpoint) never get a token; a `google_oidc` endpoint is sent without following redirects.
- **Rejected configurations** (permanent errors, no request sent): unknown `auth.type`, missing audience, any configured `Authorization`, `Proxy-Authorization`, or `X-API-Key` header on such an endpoint, any configured `X-Request-ID`.
- **Token source:** minted per attempt from the metadata server with `format=full` so `email` and `email_verified` are present; never stored, printed, or included in results, email, or logs; a mint failure sends no request.
- **Runtime identity:** the existing dedicated `<RUNNER_RUNTIME_SA>`, never the default compute account (the runner deploy keeps it; do not add a flag that changes it).
- **Retries:** `401` and `403` are permanent; per-endpoint `max_attempts` (1 for `/sync`); the internal retry budget uses the real 300 s Cloud Scheduler attempt deadline, not 1800 s.
- **`X-Request-ID`:** one UUIDv4 per endpoint execution, reused on internal retries, recorded and logged.
- **Timeout (A5).** Estimated worst case about 240 s (about 20 provider calls at 10 s each, about 30 s cold chain, about 10 s database); typical healthy run about 30-75 s (estimates; **[OP] 8** measures it). The `/sync` timeout is **270 s** (connect 10 s), above the estimate and below the 300 s gateway, Cloud Run, and proxy limits; revisit if the measured maximum exceeds 200 s. With no internal retry the runner never overlaps itself. Cloud Scheduler retries the whole job on a non-2xx result (**[OP] 13**, **[OWNER] O4**); an overlap is unlikely and harmless because upserts are idempotent.

## 8. Limit on the workload's `/sync` body

The workload sends no body. The proxy denies with `403` any workload `/sync` request with a body other than empty or `{}`, or with a non-empty query string. Effective limits: `lookback_days` 365 and `forward_days` 35. The user path keeps the backend limits until `IMP-046`.

## 9. Rollback facts (condition C2)

- A merge to the proxy's `main` runs `gcloud run deploy --source=.` with `--set-env-vars`: a new revision with exactly the listed variables (manual edits are dropped). If traffic follows the latest revision it gets 100%; if traffic is pinned to a named revision, the new revision gets 0% and the pin stays (documented Cloud Run behavior, **unverified here: [OP] 2**). While pinned, the post-deploy `/health` check hits the old revision, so a green deploy does not prove the new code is serving.
- **Primary rollback:** revert the enabling PR (grants back to empty); the next workload call gets `403`. **Emergency rollback:** shift traffic to the named previous revision, then restore with `update-traffic --to-latest` before or right after the next merge.
- Commands to record (placeholders; the owner runs them): `gcloud run services describe` (traffic and latest revision), `gcloud run revisions list`, `gcloud run services update-traffic ... --to-revisions=<PREVIOUS_REVISION>=100`, `... --to-latest`, and `gcloud scheduler jobs pause|resume <SCHEDULER_JOB>` (pausing also stops the non-PF endpoint the runner calls).
- Never roll back with a human token, by restoring `X-API-Key`, or by making a route public.

## 10. Documentation and Postman changes (Phase B)

- **`pf-svc-gateway-proxy`:** README (two principal types); `docs/operations.md` (policy module, variable names, how to enable a scope in a separate PR, the `401`/`403` table, log fields, rollback commands and the pinned-traffic trap); `AGENTS.md` contracts (classification by issuer, workload headers never forwarded from callers, no introspection or cache on the workload path, deny by default).
- **`pf-svc-reference`:** `docs/api.md` Authentication (workload access only through the proxy, users unchanged, the option (b) residual risk, proxy-emitted `401`/`403`) and Sync (callers are an `ACTIVE` user or a workload with `reference.sync`, empty workload body, and **fix** the claim that indices use a fixed 12-month window: months = `lookback_days // 30`); the app description wording.
- **`gcp-scheduler-runner`:** README (outbound OIDC, the `auth` block, `WORKLOAD_TOKEN_HOSTS`, runtime service account, no retry on `401`/`403`, `X-Request-ID`), `.env.example`, and the Cloud Scheduler notes (300 s budget).
- **`pf-postman`:** `POST /reference/sync` negative cases (no token, malformed bearer, spoofed `X-PF-*` without a token: all `401`; spoofed principal headers with a user token on an income read: unchanged); an optional manual workload request with an empty token variable excluded from automated runs; remove the "gateway validates `X-API-Key`" wording.
- **`pf-base` root `AGENTS.md`:** one shared rule: `X-PF-User-*` and `X-PF-Principal-*` are set only by the proxy, which strips caller-supplied ones; a backend may decide on them only after verifying the caller is the proxy runtime identity; principals and scopes are defined only in this contract.
- **`pf-improvements`:** the `IMP-045` and `IMP-046` briefs cite this file (A2).

## 11. Owner decisions (recorded 2026-12-12) and open points

Decided:

- **O1 = option (b).** Reference enforces nothing in `IMP-029`; the IAM-only boundary is the recorded residual risk, owned by `IMP-046`. This replaces the earlier "(a) if small" preference because `pf-thinker` showed (a) changes the shared deploy workflow and rests on an unverified Cloud Run behavior. Condition: only the proxy and income runtime service accounts hold `run.invoker` on reference (**[OP] 6**).
- **O2.** The workload audience is a non-routed path on the gateway host (section 3), stored as a GitHub `GCP` environment variable and referenced as `${PF_WORKLOAD_AUDIENCE}`; the owner sets the final value.
- **O3 (superseded by the 2026-12-12 inventory).** The runner already runs as its own dedicated service account (not the default compute account) and that account holds no project-level role, so no service account has to be created and no `actAs` grant is needed. The earlier assumption (inferred from a deploy command without `--service-account`) was wrong: an update keeps the existing account. The runner's unique ID, needed for the allowlist, is fetched with one read-only command and stored in the GitHub `GCP` variables, never in the repository. The brief's "no new grant" wording holds again.
- **O4.** Lower Cloud Scheduler to one retry, after confirming the live value (**[OP] 13**). Reason: a non-2xx result re-runs the whole job, including the non-PF endpoint; the sync is idempotent and a missed day heals the next day.
- **O5.** A permanent post-deploy traffic check in the proxy `deploy.yml` is a follow-up, not part of `IMP-029` (the proxy takes one change at a time); design it with `pf-thinker` next to `IMP-048`, which touches the same file.
- **O6.** `IMP-045` should decide a separate scope (for example `reference.export.stop`) for `POST /reference/exports/jobs/stop`; it is the most destructive export route and the macro does not need it. Noted in the `IMP-045` brief; this contract keeps one `reference.export` scope until that decision.

- **O7 (confirmed by the owner, 2026-12-12).** Policy transport: grants and the route catalog in a reviewed module in the proxy repository, identities and the audience in comma-free environment variables from the `GCP` variables (section 4). It is what makes reverting the enabling PR the primary rollback, so it must be confirmed before Phase B.

Open: the **[OP]** list below.

- **O1.** Option (a) or (b) for reference (recommended: (b)).
- **O2.** The `WORKLOAD_AUDIENCE` value.
- **O3.** Create a dedicated runner service account, which needs a narrow `actAs` grant.
- **O4.** Keep Cloud Scheduler `--max-retry-attempts=3` or lower it.
- **O5.** A permanent post-deploy traffic check in the proxy `deploy.yml` that warns or fails when the latest revision does not hold 100% (recommended over forcing `--to-latest`; needs a `pf-thinker` design).
- **O6.** Whether `IMP-045` splits `reference.export` (the stop-all route).

The `run.invoker` restriction in section 6 is the condition of option (b) (**[OP] 6**); only **[OP] 14** depends on option (a).

**[OP] list (sanitized, on the Issue):** 1 current proxy revision and traffic split; 2 effect of a merge while traffic is pinned; 3 the runner's current runtime service account; 4 the dedicated runner service account (email and unique ID, as `GCP` variables); 5 the `WORKLOAD_AUDIENCE` value; 6 `run.invoker` holders on reference and on the proxy; 7 the reference Cloud Run timeout (expected 300 s); 8 measured `POST /sync` latency for the last 30 successful runs; 9 the last successful sync date and the B3 baseline counts; 10 runner branch protection and required checks; 11 B1 evidence; 12 the real runner token carries `email`, `email_verified`, `sub`; 13 live scheduler retry and backoff values; 14 only with option (a): whether Cloud Run strips the ID-token signature.

## 12. Inventory results (2026-12-12, read-only commands run by the main session)

- **[OP] 3, runner account:** the `gcp-scheduler-runner` Cloud Run service runs as a dedicated service account, not the default compute account, and that account holds no project-level role (`[OP] 4` is a lookup, not a creation). Its unique ID was obtained for the allowlist and is not recorded here.
- **[OP] 6, `run.invoker` holders:** on `pf-svc-reference` only the proxy and income runtime accounts, which satisfies the option (b) condition. On the proxy: the API Gateway backend and service-agent accounts, the proxy's own account, and the legacy gateway account that `IMP-035` removes. On income and user: the proxy and the service's own deployer.
- **[OP] 7, timeouts:** every PF service and the runner have a 300 s Cloud Run timeout.
- **[OP] 13, scheduler:** the runner job runs daily at 04:30 UTC with 3 retries, a 30 s minimum backoff, and a 300 s attempt deadline (so `O4` lowers 3 retries to 1). Two other jobs (the `pf-svc-user` identity outbox and the weekly lifecycle audit) are not related.
- **[OP] 9, last syncs (reference `/sync` requests, last 30 days):** the last successful run was 2026-12-11 21:58 UTC (`200`, about 15 s). The scheduler's last success was 2026-12-03 04:31 UTC; later daily runs return `401` at the proxy (latest seen 2026-12-12 04:30-04:35, three attempts each). So the reference data was refreshed on 2026-12-11, not stale since 2026-12-05 as assumed; the missing-date baseline counts still need the database.
- **[OP] 8, latency:** the sampled successful runs took 5-72 s, with 52 s and 71 s on cold daily runs. A 60 s runner timeout would have failed those; the 270 s timeout holds, and the measured maximum (about 72 s) is far below the 200 s revisit threshold.
- **[OP] 10, runner repository:** `mrturo/gcp-scheduler-runner` is public and its `main` branch is **not protected** (no required checks, reviews, or force-push restriction). Condition C5 requires this to be confirmed before any runner change, so the owner must protect the branch first (or accept the risk explicitly).
- **[OP] 9, B3 baseline (read-only `SELECT`s on the production database, 2026-12-12; counts and dates only):**
  - **Exchange rates:** USD and EUR last date 2026-12-11 (1 day ago), about 250 rows in the last 365 days and 20 in the last 30 (business days; no gap). UF last date 2026-12-31 (19 forward days published), 30 of 30 in the last 30 days. UTM last period 2026-12 and IPC_CL last period 2026-11, 12 of 12 months each.
  - **Income tax brackets: a real gap.** Every month from 2013 to 2026-10 has its set of rows (8 per month in recent years, each closed by a `valid_to`), but **2026-11 and 2026-12 have none** (16 rows missing). A payroll period in those months finds no bracket.
  - **Why the scheduler would not close it:** the sync skips any year that already has at least one bracket row (`pf-svc-reference` `sync_recent_market_data.py:314-318`, per the reader), so 2026 is skipped and Nov-Dec 2026 stay missing even after Phase B. B3 therefore cannot be proven for brackets through `/sync` alone: use the existing bracket refresh route (user path, allowed today) or fix the completeness check in `pf-svc-reference` (separate change, not in `IMP-029`).
- **Still open:** [OP] 1 and 2 (the proxy revision and the pinned-traffic effect: the proxy now serves revision `00041-llv` at 100% on latest, and the rollback floor is `00041-llv`); [OP] 4 and 5 (store the runner account email and unique ID and the audience as `GCP` variables); [OP] 9 baseline counts (database); [OP] 11 and 12 (after Phase B).
- **Tax bracket gap closed (2026-12-12):** on the owner's order, the owner ran the existing refresh route for year 2026 (`POST /reference/income-tax-brackets/refresh`, `200`, `upserted: 96`). A read-only check afterwards shows 8 rows for each month from 2026-09 to 2026-12 (each closed by its `valid_to`) and 96 rows over 12 months for both 2025 and 2026, so 2026-11 and 2026-12 now exist. The structural cause (the sync skips years that already have any bracket row) is unchanged and is the subject of a separate `pf-svc-reference` change; until it is fixed, a missing month in a year with existing rows needs this manual refresh.

