# Draft: IMP-029 contract amendment 1 (for IMP-056)

Date: 2026-12-16

Status: applied on 2026-12-16 to contract.md and the root AGENTS.md; pending technical review

Level: L

Scope: The exact replacement and insertion text for `records/IMP-029-scheduler-workload-authentication/contract.md` and for the root `AGENTS.md`, so that `pf-ops-billing` can be a workload-only backend. Line numbers refer to the files as they stand on 2026-12-16; recheck them when applying.

Related artifacts: `recommendation.md` (sections 2, 5 and 8); `brief.md`; `records/IMP-029-scheduler-workload-authentication/contract.md`

Approved: 2026-12-16 by the owner (conversation); applied to the contract and the root `AGENTS.md` on 2026-12-16. Renewed the same day after the technical and security review: section 6a was rewritten with the real residual risk and the compensating controls (`--max-instances=1`, `--concurrency=1`, a minimum interval between runs), and the G5 waiver was renewed with that corrected text. The applied `contract.md` is authoritative where this draft differs. Line numbers of `deploy-reusable.yml` drifted: `:92` is now `:97`, the token mint is `:827`, and the legacy remove-secrets step is about `:632-636`.

Superseded-by: none

## Contract amendment (`contract.md`)

1. **Line 5 (Status), append:** ` Amended on <DATE> by IMP-056 (amendment 1, section 13): workload-routable services are the closed set {reference, billing}; billing is workload-only; scope billing.report added disabled.`

2. **Line 27 (role row), replace the last cell with:** `none at the first proxy deploy; reference.sync in the IMP-029 enabling PR; billing.report in the IMP-056 enabling PR`

3. **Line 34 (A3), replace with:**
   `- **A3 (amended by IMP-056).** IMP-029 leaves user access to every reference route unchanged: POST /reference/sync stays reachable by an ACTIVE user, and no reference route is workload-only; any change to user access on reference belongs to IMP-046. A whole service may be workload-only through the user-access table (section 4): every request to it that is not classified as a workload is denied. The only workload-only service is billing (IMP-056).`

4. **After line 51 (catalog table), insert the row:** `| billing.report | POST /billing/reports/daily | IMP-056 (enabling PR) |`

5. **Line 54, replace with:**
   `- **Workload-routable services (closed set, G1):** exactly {reference, billing}, a code constant WORKLOAD_SERVICES in the proxy (main.py), never policy data; changing it needs an ADR and an amendment of this contract. **Permanently denied to workloads:** every /income/* and /user/* route; the service check runs before route matching and the loader rejects any route whose service is outside the closed set, so no policy can grant them. Scope names are namespaced (G4): the prefix before the first "." equals the service of every route in the scope; the loader rejects any other combination.`

6. **After line 55, insert:** `- **billing.report constraints:** empty query string; body empty or exactly {}. The report date, periods and recipient are never request fields.`

7. **Line 72 (schema), replace with:**
   `Schema: version (2), scopes (routes with service, method, path, query and body constraints), principals (role name, email variable, subject variable, granted scopes). Code constants in main.py, outside the policy: ENABLED_SCOPES ({reference.sync}; each item extends it with tests), WORKLOAD_SERVICES, and USER_ACCESS (a map from every backend service name to allowed or denied). USER_ACCESS is a separate failure domain: an invalid policy denies workloads only, and USER_ACCESS never lives in the policy. A new scope enters the catalog disabled: listed in scopes and in the proxy's known-scope set, not in ENABLED_SCOPES, not granted. Enabling is one reviewed PR that adds the scope to ENABLED_SCOPES and to the grant together, because a granted but not enabled scope invalidates the whole policy and would also deny reference.sync.`

8. **Line 74 (loader), replace the clause** `a route has a service other than reference or a method other than GET/POST` **with** `the version is not 2, a route has a service outside WORKLOAD_SERVICES or not equal to its scope's prefix, or a method other than GET/POST`. **Then append:** `USER_ACCESS is a module constant, so an invalid policy never changes user access; a unit test asserts that USER_ACCESS names every key of the backend map. An optional backend (user, billing) whose URL is empty is an unknown service (404 Unknown backend service.) before any authentication; a missing BILLING_URL never affects /reference, /income or /user (G6). The proxy deploy grants billing invoke only when BILLING_URL is non-empty.`

9. **Line 76 (matching), insert at its start:** `A compiled route keeps its service; a route matches only when its service equals the request's service and its method and path match.`

10. **After line 76, insert a new paragraph:**
    `**User access (G3).** For every request not classified as a workload, after the request-ID, unknown-service and /user/internal/* checks and before _user_context, the proxy reads USER_ACCESS[service] in the non-workload branch of forward. Any value other than exactly allowed (missing entry, invalid value, table not a map) denies with 403 {"detail": "Operation not permitted."}, the identical workload-denial body. There is no token verification, no introspection and no user-cache access. This applies to every method, including OPTIONS and HEAD, and to no token, a malformed token, an Identity Platform token, and a Google token found only in Authorization. Values: reference, income, user: allowed; billing: denied. A test asserts that the table names every backend the proxy routes to, so a new backend is denied to users until it is listed. Log: user_path_denied with service, method and reason code (workload_only or user_access_invalid), never a header or token. IMP-046 extends USER_ACCESS (per route if it needs to) and does not replace it; A3 keeps reference user access allowed.`

11. **Line 82 (403 row), replace the case cell with:** `Verified token but unknown principal, scope not granted, service outside WORKLOAD_SERVICES, route not in catalog for the request's service, constraint violated, encoded path, or empty/invalid policy; or a non-workload request to a service whose user access is not allowed`

12. **Line 87, retitle** the heading as `## 5. Trusted proxy-to-backend context`. **Line 95, append:** `pf-ops-billing makes no authorization decision on these headers (section 6a).`

13. **After line 109, insert section 6a:**
    `## 6a. Billing caller verification (IMP-056): IAM alone. run.invoker on pf-ops-billing is held by the proxy runtime account (proxy deploy loop) and the billing deployer (shared /health smoke test); principals with project-level roles that include invoke permission are inventoried and recorded before the enabling PR ([OP]); any other holder is removed or documented; no allUsers or allAuthenticatedUsers binding exists (checked). No header check (presence never counts). Residual risk: a holder can call POST /reports/daily directly, bypassing the proxy policy; impact: at most an extra email to the fixed configured recipient, one query capped at 1 GiB and SMTP quota use; nothing is returned or written. Owner: IMP-036. This waives architect guardrail G5 for IMP-056 by owner decision <DATE>.`

14. **Section 7, after line 119, insert:**
    `IMP-056 endpoint: {"url": "https://<GATEWAY_HOST>/billing/reports/daily", "method": "POST", "auth": {"type": "google_oidc", "audience": "${PF_WORKLOAD_AUDIENCE}"}, "timeout": 120, "max_attempts": 1}. Timeout order: service work budget 60 s < runner 120 s < gateway deadline 150 s < Cloud Run and proxy 300 s.`

15. **Section 10, append:** `- **pf-ops-billing (IMP-056):** docs/api.md (workload-only route, status-and-counts response, error codes); docs/operations.md (caller-verification residual risk, Parameter Manager versioning, SMTP rotation).`

16. **New section 13:** `## 13. Amendment 1 (IMP-056, <DATE>)` listing points 3 to 14 and stating what is unchanged: issuer classification, WORKLOAD_AUDIENCE, the 401/502 rows, the reference.sync constraints, the runner auth rules, and the option (b) residual risk for reference.

## Root `AGENTS.md`

- Lines 243-246, replace with: `- Trusted caller context: the X-PF-* context headers (X-PF-User-*, X-PF-Principal-Type, X-PF-Principal, X-PF-Scope) are set only by pf-svc-gateway-proxy, which never forwards caller-supplied X-PF-* headers. A backend may make an authorization decision on them only after verifying that the caller is the proxy runtime identity; a backend that does not verify it relies on Cloud Run IAM alone, makes no authorization decision on these headers, and records that residual risk. Principals, scopes, workload-routable services and workload-only services are defined only in the IMP-029 contract.` This is needed because the current `X-PF-Principal-*` pattern does not literally cover `X-PF-Principal` or `X-PF-Scope`.
- Line 236: change "a `pf-svc-*` backend" to "a `pf-svc-*` or `pf-ops-*` backend".
- Line 247: change "for `pf-svc-*` traffic" to "for `pf-svc-*` and `pf-ops-*` traffic".
- Line 154: add `pf-ops-billing` to the HTTP surface list.
- After line 51 (repository map), add a row for `pf-ops-billing` ("Platform operations: daily cloud-cost report from the Cloud Billing export") and this paragraph: `**Platform-operations services (pf-ops-*).** A pf-ops-* repository runs an operation on the platform that hosts PF, not a PF product domain. It has no database, never reads or writes PF domain data or tables, is reached only through the API Gateway and pf-svc-gateway-proxy as a workload-only service, owns its docs/api.md, and follows every rule this file states for pf-svc-* backends. Adding one requires an amendment of the IMP-029 contract.`
- Ownership table (after line 111): `| Platform cloud-cost reporting | pf-ops-billing | the owner (email); gcp-scheduler-runner (trigger) |`
- Documentation contracts list: add `modules/pf-ops-billing/docs/api.md`.

## Findings the reviewers must see (verified in the proxy and shared workflow code)

1. A grant on a second service would also work under `/reference/`: compiled routes lose their service and matching ignores it (`main.py:378-383`, `:600-605`). The amendment requires service-aware matching.
2. An empty optional backend URL is `""`, not `None`, so `forward` does not return 404 (`main.py:103`, `:702`). It must be fixed for G6.
3. Granting a scope that is not enabled denies every workload, including `reference.sync` (`main.py:429-433`). The enabling PR must change both in one PR.
4. `deploy-reusable.yml` defaults `database_secret_name` to income's database secret (`:97`). Without the no-database mode, billing would mount income's database URL. Its first deploy of a new service probably fails at about `:632-636` (inferred).
5. "Only the proxy holds `run.invoker`" cannot hold with the shared smoke test (`deploy-reusable.yml:819-827`). The billing deployer is a second holder.
