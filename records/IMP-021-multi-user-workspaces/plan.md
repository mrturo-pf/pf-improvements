# Plan: multi-user identity and workspaces

Date: 2026-12-01  
Status: runtime rollout, Postman validation, income ownership enforcement, and lifecycle tests complete; released on 2026-12-12 after owner acceptance (Project Status `Released`, coordination Issue closed as completed); follow-ups are tracked as IMP-034 to IMP-040; the non-production multi-user environment is deferred by owner decision; `pf-db` migrations 0026 through 0030 applied
Level: L

Approval history: not recorded in the original artifacts (unknown). The product-owner acceptance review of 2026-12-11 is recorded in section 11.

> **Note (2026-12-11):** the staged transition policies `INCOME_BLOCKED`, `LEGACY_ONLY`, and
> `USER_ONLY` and the `AUTH_MODE` switch named throughout this plan were a design that was never
> implemented (see the implementation amendment in `recommendation.md`). Where the text names
> `INCOME_BLOCKED` as a rollback or recovery step, the recovery that actually exists is rolling the
> service back to its previous Cloud Run revision or a forward fix; no legacy rollback is possible
> after the `NOT NULL` constraints.

## Scope boundary

`pf-cloud-infra` and IMP-022 are explicitly out of scope for this improvement and must not
be treated as prerequisites or deployment dependencies for IMP-021. This task must be
completed using the current approved repository and GCP deployment mechanisms. A future
centralized infrastructure repository may later consolidate those mechanisms, but that
follow-up must not delay, redefine, or silently change the IMP-021 authentication,
ownership, migration, or rollout gates.

## 1. Approved authorization and contracts

- [x] Open the coordination Issue and record affected repositories and dependencies.
- [x] Approve Identity Platform as the authentication authority, the stable `uid` subject
      claim, and `pf-svc-gateway-proxy` as the user-context propagation component.
- [x] Inventory and approve the health/operational endpoints that may remain unauthenticated;
      all business endpoints default to authentication required.
- [x] Select Google Sign-In as the only initial provider and exclude email/password, SMS,
      SAML, OIDC federation, and other providers from the initial release.
- [x] Keep registration closed during rollout; the allowlist contains only the legacy owner
      until constraints are applied, API Keys are retired, and the final validation gate
      passes. Open registration and adding other allowlist identities require a later
      validation decision.
- [x] Confirm the applicable Identity Platform free-tier/MAU limits and project billing
      configuration before enabling production traffic. GCP billing is enabled for
      `coreassistant-474022`, Identity Toolkit is enabled, and the official pricing table
      documents Tier 1 providers with `0` price through `50,000` MAU:
      https://cloud.google.com/identity-platform/pricing
- [x] Define the compatibility window and removal plan for legacy API Key authentication; the legacy path was retired after JWT consumer validation.
      update reference consumers and Postman before enforcing JWT-only access. API Keys must
      not select or authorize an end user's records.
- [x] Define the `pf-svc-gateway-proxy` to `pf-svc-user` private status/introspection
      contract, service identity/IAM, trusted context propagation, and a maximum 60-second
      cache. API Gateway itself provides JWT validation only; it does not perform custom
      authorization callouts or decision caching. Introspection remains an application-
      internal route not published through API Gateway.
- [x] Restrict `pf-svc-gateway-proxy` Cloud Run invoker permission to the API Gateway
      service account; restrict the `pf-svc-income`, `pf-svc-reference`, and `pf-svc-user`
      Cloud Run services to the proxy service identity. Enforce route separation within
      `pf-svc-user` application routing; IAM is service-level, not per-route.
- [x] Define the disable flow: update `USR_USER`, enqueue an idempotent Identity Platform
      disable/revoke action, reject disabled context at the proxy/backends, and process
      retries through a Cloud Run Job scheduled by Cloud Scheduler. The Job connects directly
      to Neon and does not invoke `pf-svc-user` over HTTP; use the same Job path for manual
      operational disablement.
- [x] Approve logical user deactivation; physical deletion and automatic income ownership
      transfer are not part of the initial release.
- [x] Confirm the canonical legacy single-user owner and evidence for the income backfill;
      this is an implementation fact, not a change to the approved ownership policy. Before
      any production backfill, connect with the dedicated Neon runtime identity, verify whether
      the canonical Identity Platform UID already exists in `USR_USER`, and provision it through
      `pf-svc-user` if absent. Record the Neon verification result and UID before continuing.
- [x] Define API contracts for self-deactivation, workspace, invitation, membership, and
      administrator operations; user creation remains internal JIT only. Profile lookup is
      not an approved endpoint in this release and is intentionally not exposed.
- [x] Define audit events without storing tokens or sensitive identity payloads; the approved
      catalog and retention/forbidden-field rules are recorded in
      `evidence/authorization-contract-gates-2026-12-08.md`.
- [x] Document that Identity Platform tenants, if enabled later, are not PF workspaces and
      cannot replace `USR_WORKSPACE` membership.

## 2. Database design in `pf-db`

- [x] Create `USR_USER`, `USR_WORKSPACE`, `USR_WORKSPACE_MEMBER`,
      `USR_WORKSPACE_INVITATION`, `USR_REGISTRATION_ALLOWLIST`, and
      `USR_IDENTITY_ACTION_OUTBOX` with documented keys, unique subject/membership/invitee-email
      rules, invitation status, approval lifecycle, retry state, indexes, timestamps, and
      identifier-length compliance. Invitations store normalized invitee email, not `USER_ID`;
      pending invitations do not count toward workspace invariants. Implemented by `pf-db`
      migration `0026_user_identity_workspace_schema.py`, merged in PR #37.
- [x] Add uniqueness for identity subjects, workspace/user membership pairs, and normalized
      registration-allowlist emails. Migration `0026` also adds invitation token/target
      uniqueness and outbox idempotency.
- [x] Define invitation TTL as 7 days and lazy expiry on acceptance; scheduled cleanup is
      optional and not required for correctness.
- [x] Normalize allowlist emails by trimming surrounding spaces and converting to lowercase;
      do not remove dots or plus suffixes. Verify workspace invitations do not grant
      registration approval; registration uses the separate normalized-email allowlist.
- [x] Define allowlist revocation as blocking only new registration; it must not deactivate
      an existing `USR_USER`.
- [x] Implement transaction-safe creation, invitation, acceptance, exit, promote, demote,
      removal, and archival rules; workspace creation makes the creator the first member and
      administrator atomically. Self-join is not enabled initially. Archival revokes all
      pending invitations and acceptance for archived workspaces is rejected.
- [x] Prove that a workspace cannot exist without a member or administrator, including
      concurrent membership changes and administrator removal. PostgreSQL integration coverage
      is merged in `pf-svc-user` PR #12 and verifies active-member/admin invariants after
      concurrent demote/remove operations.
- [x] Add dedicated runtime grants for `pf-svc-user`; do not reuse owner/migration roles.
- [x] Grant the minimum approved Identity Platform administration permission to the
      dedicated Cloud Run Job service identity for disabling users and revoking refresh tokens;
      `pf-svc-user` runtime does not receive this permission. Validate the exact project-scoped
      IAM role before deployment.
- [x] Define the staged income constraint migration in `pf-db`: add the ownership column as
      nullable before cutover, then apply the physical FK with `ON DELETE RESTRICT` and
      `NOT NULL` only after the ownership-aware observation window. Do not use cascading
      deletion across domains.
- [x] Load the legacy owner's normalized email as the first active
      `USR_REGISTRATION_ALLOWLIST` entry without storing a password or provider secret. This
      allowlist step is separate from the required Neon `USR_USER` UID verification/provisioning
      gate.
- [x] Require the legacy owner to complete Google Sign-In with `email_verified=true`, resolve
      the canonical `uid`, and define/test the initial income ownership backfill while
      `USER_ID` remains nullable. Stop on ambiguity.
- [x] Document rollback boundaries and migration ordering. Legacy rollback is allowed only
      before applying the `NOT NULL`/FK constraint phase; after constraints are enforced,
      use `INCOME_BLOCKED` followed by forward-fix with `USER_ONLY` because legacy income
      cannot write `USER_ID`.

## 3. New `pf-svc-user`

- [x] Create the independent service repository and local `AGENTS.md`. The service repository,
      persistence, authorization, deployment, and runtime contracts are implemented and validated
      in the merged `pf-svc-user` changes described below.
- [x] Complete allowlist-gated just-in-time user provisioning and the initial workspace CRUD
      with authorization checks; workspace creation makes the creator the first member and
      administrator. Workspace deletion means archival; physical deletion is not part of the
      initial release. The `USR_USER` persistence adapter, private introspection wiring, and
      workspace lifecycle exist in `pf-svc-user`. Allowlist-gated introspection rejects unknown
      identities, preserves existing lifecycle state, and has PostgreSQL/production evidence.
- [x] Implement self-deactivation only with an explicit confirmation field and
      `auth_time` no older than 5 minutes; workspace-admin endpoints cannot deactivate users,
      and no system-admin API role exists in this release. If other active workspace members
      remain and the user is the only admin, reject with stable
      `WORKSPACE_ADMIN_TRANSFER_REQUIRED`; the user must promote another member first.
      Mark the database user disabled first, enqueue the idempotent Identity Platform
      disable/revoke action, and process it with the Cloud Run Job scheduled by Cloud
      Scheduler; the Job connects directly to Neon and does not invoke `pf-svc-user` over
      HTTP. Document future reactivation as the only recovery. End-to-end API and PostgreSQL
      coverage is merged in `pf-svc-user` PR #13 with `17 passed` tests.
- [x] Implement membership invitation/acceptance by normalized email without a user-search
      endpoint or registration-status disclosure; return generic responses and require the
      invitee's verified JWT email to match the invitation exactly before acceptance. Invitations
      expire after seven days, store only a token digest, and are single-use. The private
      user-status/introspection operation is exposed for `pf-svc-gateway-proxy` use. Covered by
      PostgreSQL integration tests in `pf-svc-user`.
- [x] Complete evidence for the emergency disable operation for the Job parameter map
      `workspace_id -> successor_user_id`; the implementation locks affected workspaces in
      ascending ID order, requires active member successors, promotes successors, and disables
      the target atomically. PostgreSQL integration coverage is merged in `pf-svc-user` PR #16
      and verifies valid multi-workspace transfer, outbox creation, missing/inactive/non-member
      successor rejection with rollback, and sole-member archival.
- [x] Complete explicit API/repository evidence for rejecting last-member and
      last-administrator removal with stable errors. The repository locks the workspace and
      active members and PostgreSQL integration coverage is merged in `pf-svc-user` PR #17;
      HTTP error mapping coverage is merged in PR #18. Together they verify
      `WORKSPACE_LAST_MEMBER`, `WORKSPACE_ADMIN_TRANSFER_REQUIRED`, HTTP `409`, rollback, and
      membership preservation. Multi-workspace emergency transfer ordering is covered by the
      concurrent PostgreSQL test and participant/workspace lock ordering merged in
      `pf-svc-user` PR #19.
- [x] Add health, error, correlation, logging, and API documentation consistent with the
      ecosystem contracts. Keep proxy liveness public and backend health reachable only by
      native Cloud Run probes, not publicly invokable. Do not implement reactivation in the
      initial release. The complete contract is merged in `pf-svc-user` PR #14, including the
      endpoint reference, stable error matrix, and liveness/probe separation. **Correction
      (2026-12-12):** this item originally also listed `X-Request-ID` propagation. `pf-svc-user`
      does not implement it in its own source (the proxy enforces the contract and forwards the
      id) and its `docs/api.md` records the gap. This is a gap against the ecosystem-wide backend
      correlation contract and stays open, tracked by IMP-031.
- [x] Add the complete unit, repository, API, concurrency, and contract test matrix, including
      self-deactivation, administrator transfer, and workspace lifecycle coverage. The matrix
      and explicit unit/contract suites are merged in `pf-svc-user` PR #15; validation reports
      `28 passed` with PostgreSQL (`16 passed, 12 skipped` without the database) after the
      removal API contract and emergency-disable concurrency coverage in `pf-svc-user` PRs
      #18 and #19.
- [x] Implement the Cloud Run Job entrypoint, ADC-backed Identity Platform adapter, bounded
      outbox processing, retry state, and deployment/IAM/Scheduler documentation. The dedicated
      Cloud Run Job, Scheduler, Neon secret access, custom Identity Platform role, and manual
      execution boundary are deployed and validated. Manual operators do not receive service
      invoker on `pf-svc-user` for this path.

## 4. `pf-svc-gateway-proxy` implementation

- [x] Read and revalidate the user JWT from `X-Forwarded-Authorization`; use
      `X-Apigateway-Api-Userinfo` only as API Gateway metadata, never as the sole identity
      proof. The initial proxy slice verifies the approved audience and `email_verified`.
- [x] Invoke `pf-svc-user`'s idempotent JIT upsert/introspection operation and propagate its
      allowlist decision and user status; the proxy must not implement allowlist or insert
      logic. Unknown identities are rejected, existing lifecycle state is never modified,
      and an unavailable `pf-svc-user` fails closed without forwarding the request.
- [x] Implement the maximum 60-second ACTIVE/DISABLED cache, including cache expiry and
      fail-closed behavior when status cannot be refreshed. The proxy cache is bounded by
      `USER_CONTEXT_CACHE_SECONDS` and capped at 60 seconds.
- [x] Mark scoped `LEGACY_NO_USER` consumer/key behavior as N/A after API-Key retirement; no legacy
      consumer path remains in the final JWT-only runtime:
      `REFERENCE_ONLY` consumers reach only reference, and the `INCOME_ONLY` consumer reaches
      only pre-constraint income. A `REFERENCE_ONLY` key is rejected by income under every
      policy, and an `INCOME_ONLY` key is rejected by reference. Keep income policy separate:
      `INCOME_BLOCKED` during rollback checks, `LEGACY_ONLY` during the safe legacy window,
      and `USER_ONLY` after ownership deployment.
- [x] Generate the trusted internal user context and invoke protected backends with the
      proxy service identity; reject forged or malformed contexts. The proxy strips client
      context headers and emits only the introspected `X-PF-User-ID`/`X-PF-User-Status` values.
- [x] Route `pf-svc-user` business endpoints through the proxy while keeping introspection
      as an application-internal route not published through API Gateway; separate it from
      user-facing routes by application routing, not per-route IAM. The proxy now blocks
      `/user/internal/*`, the gateway OpenAPI publishes 11 user business paths (12 operations)
      with Identity Platform JWT security, and the deploy workflow configures `USER_URL`,
      `IDENTITY_PLATFORM_AUDIENCE`, and `roles/run.invoker` for the proxy runtime identity.
      Production verification on 2026-12-09 confirmed the deployed proxy has the user URL and
      audience, `pf-svc-user` grants invoker only to `pf-svc-gateway-proxy`, `/user/workspaces`
      reaches JWT enforcement with `401 Jwt is missing`, and `/user/internal/v1/identity/introspect`
      returns gateway `404` because it is not an API Gateway route.
- [x] Add proxy unit, cache, token-header, JIT-provisioning, outage, IAM, and integration
      tests, including first-login and disabled-user scenarios. The proxy has 11 passing
      unit tests covering JWT/introspection, cache hit/expiry, token headers, first-login/JIT,
      outage, rejected identities, and disabled users. Read-only production validation confirms
      proxy-only `pf-svc-user` IAM and deployed `/user/*` JWT/hidden-introspection behavior.
      The authenticated deployed first-login/disabled-user integration is **deferred by explicit
      owner decision (2026-12-11)**: it needs two approved non-owner test identities and a
      production `USR_USER`/allowlist change. Accepted risk: the disabled-user rejection is
      covered by unit tests only, not against the deployed chain; the proxy fails closed and
      caches status for at most 60 seconds. The opt-in tests
      (`tests/test_deployed_integration.py`) and the runbook remain available. Evidence and
      runbook: `evidence/gateway-proxy-test-and-iam-2026-12-09.md`. **Update (2026-12-12):** the
      disabled-user case was then executed against the deployed gateway with the production test
      identity (deactivation `204`, then `403` on a user route and a business route, no request
      reaching income): `evidence/disabled-user-deployed-verification-2026-12-12.md`. The
      first-login case remains deferred.
- [x] Keep proxy liveness health public and use native Cloud Run startup/liveness probes
      for private backends; backend health must not require an end-user JWT and must not be
      publicly invokable. Deployed on 2026-12-11: native HTTP startup/liveness probes on
      `/health` for all four services, keyless `GET /health` for the proxy through API Gateway
      (`200`), and backend health no longer published (`404`). Evidence:
      `evidence/probes-and-gateway-health-2026-12-11.md`.

## 5. `pf-svc-income` migration

- [x] Inventory the `INC_` tables and endpoints. User-owned entities are documented in
      `pf-db/docs/tables.md`; global income catalogs remain shared reference data and are
      explicitly excluded from ownership columns.
- [x] Add required user references and migration/backfill support for every income entity,
      keeping `USER_ID` nullable through initial backfill, cutover, and observation. The
      additive `pf-db` migration `0027` now adds nullable `USER_ID` to employers, contracts,
      personal pension/health/compensation plans, payroll concepts, payroll entities, and PDF
      templates, plus `ON DELETE RESTRICT` foreign keys and indexes. The guarded idempotent
      backfill script is prepared, but cannot run until the canonical legacy owner UID is known;
      runtime writes remain pending.
- [x] Require verified Identity Platform user context on create, read, update, delete,
      import, and prediction flows; migrate the existing income client to JWT before
      switching income to `USER_ONLY`. Add a runtime `AUTH_MODE=JWT|API_KEY` configuration
      so rollback can return the client to the `INCOME_ONLY` key without redeploying it.
      Do not revoke that key until the `NOT NULL`/FK constraint phase is complete. Income now
      has a staged context gate for trusted `X-PF-User-ID`/`X-PF-User-Status`, nullable
      ownership ORM mappings, write assignments, read predicates, and cross-user integration
      coverage. Production backfill, Neon verification, and `USER_ONLY` activation remain pending.
      **Correction (2026-12-11):** this check was marked complete before it was true. The
      `AUTH_MODE=JWT|API_KEY` switch was never implemented, the user-context gate was defined
      but never installed in the app, and `AUTH_MODE=USER_ONLY` was never present in the Cloud
      Run environment. It became true with `pf-svc-income` PR #66 (fail-closed middleware, no
      `AUTH_MODE`). See section 9, "Correction (2026-12-11)".
- [x] Ensure cross-user identifiers cannot bypass ownership filters. **Correction
      (2026-12-11):** before `pf-svc-income` PR #65, cross-user update and delete by id were
      possible and several reads and inserts were unscoped; PR #65 closed them.
- [x] Explicitly reject workspace-only authorization and workspace sharing in this phase.
- [x] Add positive same-user and negative cross-user authorization tests. **Correction
      (2026-12-11):** the cross-user repository test was skipped in CI before PR #65, which
      added real-PostgreSQL cross-user isolation and ownership-insert tests that run in CI.
- [x] Update `docs/api.md`, fixtures, and deployment configuration. Completed 2026-12-11:
      `pf-svc-income` PRs #65 and #66 (authentication and ownership section, fail-closed
      contract, `AUTH_MODE` removed, trusted-header fixtures), `pf-svc-reference` PR #40
      (retired API key), and `pf-postman` PR #32 (local trusted headers).
- [x] Mark the pre-ownership `LEGACY_ONLY` policy rollout as historical/N/A after the final JWT-only `USER_ONLY` cutover and API-Key retirement:
      block JWT contexts from income and allow `LEGACY_NO_USER` only for the dedicated
      `INCOME_ONLY` consumer/key. Configure a closed `REFERENCE_ONLY` consumer/key list for
      legacy reference clients; arbitrary API Keys are rejected. With ownership-aware income,
      switch to `USER_ONLY` and reject legacy.
- [x] Mark the legacy delta-backfill step as historical/N/A after final ownership constraints and API-Key retirement; no legacy write path remains.
      initial backfill; verify no `INC_` row has null ownership before opening `USER_ONLY`.
- [x] Deploy ownership-aware income, open `USER_ONLY`, and observe with the allowlist frozen
      to the legacy owner; this is the real rollback window while `USER_ID` remains nullable.
      **Correction (2026-12-11):** `USER_ONLY` had no runtime effect at the time (the gate was
      not installed and the variable was not set); enforcement went live with
      `pf-svc-income` PR #66.
- [x] After observation, apply constraints in `pf-db`: add the FK as `NOT VALID`, validate
      it, add a `USER_ID IS NOT NULL` CHECK as `NOT VALID`, validate the CHECK, apply
      `SET NOT NULL` using the validated CHECK, and drop the CHECK. From this point, legacy
      rollback is prohibited.

## 6. Postman contract and validation

- [x] Add approved `pf-svc-user` requests for self-deactivation with explicit confirmation,
      workspace, invitation/acceptance, exit, and administrator operations, following
      deterministic collection ordering; no direct create-user request is included. Profile
      lookup is not an approved endpoint in this release and is therefore not added.
- [x] Implement the local Postman Identity Platform authentication helper: interactive Google
      OAuth/PKCE bootstrap, `accounts:signInWithIdp` exchange, secret local token storage, and
      automatic near-expiry refresh. The first Google consent remains intentionally interactive.
- [x] Add sanitized LOCAL/GCP environment placeholders without credentials or personal data.
- [x] Add same-user income coverage and isolated cross-user denial coverage in the correct
      Postman validation tier; do not put mutating cases in the read-only smoke subset.
- [x] Mark legacy scope cross-products as `N/A` after API-Key retirement: the legacy
      `REFERENCE_ONLY`/`INCOME_ONLY` consumer path and API-Key secret were removed, current
      consumers use Identity Platform JWTs, and JWT income/reference isolation is covered by
      the authenticated/cross-user smoke evidence.
- [x] Verify OpenAPI-to-Postman coverage against current service OpenAPI snapshots: reference `expected=19/postman=22`; income `expected=27/postman=29`; checker exit `0`.
- [x] Run the repository's Postman JSON/diff checks.
- [x] Run the exact read-only Postman/Newman smoke with a temporary authenticated environment: `24 requests`, `0 failures`; workspace-resource requests requiring unstable IDs are excluded by default.
- [x] Keep reference requests free of user/workspace variables and context.

## 7. Reference migration and future-sharing boundaries

- [x] Migrate existing reference consumers to JWT while retaining a bounded API-Key compatibility
      window; enforce JWT-only access only after consumer validation.
- [x] Verify `pf-svc-reference` endpoints and `REF_` tables remain global and unchanged;
      verify every reference business endpoint requires authentication while proxy liveness
      remains public and backend health is handled only by native Cloud Run probes.
- [x] Add no workspace columns or foreign keys to current reference data.
- [x] Record future financial-table sharing as a separate design decision when tables exist.
- [x] Define whether future tables support user ownership, workspace ownership, or both.

## 8. Validation and release

- [x] Run schema migration tests against a disposable database. The `pf-db` CI job
      `Database migration validation` runs `alembic upgrade head` against a fresh PostgreSQL 16
      service container on every pull request and every merge to `main` (it passed for
      migration 0030). `pf-svc-user` tests also replay migrations 0026 and 0030 into a
      disposable database. `0030` was additionally checked with downgrade/upgrade and a
      guarded-downgrade case; see `evidence/lifecycle-tests-and-defects-2026-12-11.md`.
- [x] Test workspace invariants under concurrent invitation/acceptance/exit/admin operations.
- [x] Test disabling a user who is sole admin across multiple workspaces, locking affected
      workspaces in ascending workspace ID order to avoid deadlocks. Test that self-deactivation
      with other active members fails with `WORKSPACE_ADMIN_TRANSFER_REQUIRED`, while a sole
      member may archive its workspace atomically.

- [x] Test emergency disablement with a valid workspace-to-successor map, and reject missing,
      inactive, non-member, ambiguous, and incomplete maps. Test multiple workspaces,
      sole-member archival, transaction rollback, and post-operation member/admin invariants.
      Completed 2026-12-11 (`pf-svc-user` PRs #30 and #31): eight rejected-map cases each assert
      the stable error and a full rollback snapshot. "Ambiguous" is not representable (the map
      is `dict[int, int]`), so it is covered as the successor-membership and status cases. The
      tests exposed that the disabled target could be named as its own successor, which left a
      workspace without an administrator; fixed with the stable code `SUCCESSOR_IS_TARGET`.
- [x] Test registration rejection for unknown/unverified Google emails and acceptance for
      allowlisted verified emails; test legacy-owner first-login provisioning.
- [x] Test self-deactivation without confirmation or recent `auth_time` is rejected and
      confirmed self-deactivation preserves ownership without a reactivation endpoint.
- [x] Test database-first disable ordering, durable outbox creation, idempotent retry, and
      eventual Identity Platform disable/revoke after a simulated external failure.
- [x] Test zero-workspace users and many-workspace users. Completed 2026-12-11
      (`pf-svc-user` PR #30): zero workspaces (JIT, empty listing, self-deactivation, empty
      emergency map) and six workspaces (listing is exactly the caller's and ordered; leave,
      archive, and demote affect only their own workspace).
- [x] Test a workspace with one member/admin and a workspace with multiple admins. Completed
      2026-12-11 (`pf-svc-user` PR #30): the sole member/admin cases assert
      `WORKSPACE_LAST_MEMBER` and `WORKSPACE_ADMIN_TRANSFER_REQUIRED`; the multi-admin cases
      cover demotion, leaving, removal, the last-admin guard, and idempotent promotion.
- [x] Verify any business request without valid authentication fails closed; verify income
      requests additionally reject missing or mismatched user ownership context. Completed
      2026-12-11: unauthenticated gateway requests return `401`; the income middleware is
      covered by 695 passing tests; legitimate authenticated traffic passes it in production;
      and authorized operator diagnostics against the private income service (identity token,
      no data read) confirmed `401 USER_CONTEXT_REQUIRED` without user headers or with a missing
      or invalid user id, `403 USER_DISABLED` for a non-active status, `401` for unknown paths
      and the spreadsheet template, `200` on `/health`, and the request id echoed on every
      rejection. Evidence: `evidence/income-direct-fail-closed-2026-12-11.md`. An earlier
      attempt failed because of a wrong `gcloud` option on a user account, not a permission
      problem.
- [x] Verify one user cannot read or mutate another user's income data. **Correction
      (2026-12-11):** reads were scoped but mutations were not verified and the code allowed
      cross-user update and delete by id. Verified by real-PostgreSQL tests with
      `pf-svc-income` PR #65; no production cross-user mutation test was run.
- [x] Mark pre-constraint income rollback as historical/N/A after the final ownership constraints; recovery is now forward-fix via `INCOME_BLOCKED`/`USER_ONLY`.
      to `AUTH_MODE=API_KEY` with its `INCOME_ONLY` key active, verifies ownership, and
      switches to legacy income. Verify re-cutover repeats delta backfill and restores
      `AUTH_MODE=JWT`/`USER_ONLY`.
- [x] Verify reference requests require authentication but do not require user/workspace
      context or alter the global `REF_` data scope; verify `LEGACY_NO_USER` cannot reach
      income in `USER_ONLY` or reach user/workspace operations. Verify it is allowed for the
      dedicated `INCOME_ONLY` client only in `LEGACY_ONLY`; `REFERENCE_ONLY` remains limited
      to reference.
- [x] Run integration, API, Postman, health, and rollback checks in dependency order.
      Completed 2026-12-11: CI on every repository, the `pf-db` migration chain with a real
      downgrade and upgrade on a disposable database, all service test suites, OpenAPI to
      Postman coverage, health and probes, rollback readiness, and a read-only Postman smoke
      against the GCP gateway (`23 of 23` requests, `126` assertions, `0` failures). The run
      exposed and fixed two defects: the gateway had no backend deadline since 2026-12-03
      (default of about 15 seconds, so the first request after idle returned `504`;
      `pf-svc-common` PR #80, config `full-proxy-pf-svc-api-20261212-deadline`) and the Postman
      collection still requested backend health that the gateway does not publish
      (`pf-postman` PR #33). Earlier smoke attempts were invalid and are not counted. No
      production rollback was exercised. Evidence: `evidence/ordered-end-to-end-run-2026-12-11.md`.
- [x] Run native Cloud Run startup/liveness probe checks for private backends and public
      proxy liveness; do not require a user JWT for backend probes. Verified read-only on
      2026-12-11 for the four deployed revisions and the gateway
      (`evidence/probes-and-gateway-health-2026-12-11.md`).
- [x] Run multi-user authorization, invitation, concurrency, and cross-user tests in a
      non-production project with its own Identity Platform configuration and test identities;
      do not expand the production allowlist for test coverage. **Deferred by explicit owner
      decision (2026-12-11).** A separate project with its own Identity Platform, test
      identities, and deployed services adds infrastructure and cost, and the scope boundary of
      this improvement excludes `pf-cloud-infra` and IMP-022. Accepted risk: multi-user behavior
      is not exercised end to end across independent identities in an isolated cloud project.
      Compensating coverage that exists: real-PostgreSQL cross-user isolation and ownership
      tests for `pf-svc-income` (PR #65), the fail-closed user-context middleware (PR #66) with a
      direct verification against the private service, the lifecycle, invitation, and
      emergency-disable tests for `pf-svc-user` (PRs #30 and #31), the proxy unit tests for first
      login and disabled users, and the read-only smoke against the production gateway with one
      user. Revisit when the allowlist is expanded or the platform environments of IMP-022 exist;
      the production allowlist must not be widened to obtain this coverage.
- [x] Verify invitation expiry, archival revocation, archived-workspace acceptance denial,
      disabled-user rejection, and that `INCOME_BLOCKED` rejects both JWT and `LEGACY_NO_USER`
      traffic. Completed 2026-12-11 with these scopes. Invitation expiry, archival revocation,
      and archived-workspace acceptance denial: real-PostgreSQL tests (`pf-svc-user` PRs #30
      and #31). They found and fixed four defects: expired invitations were never marked
      `EXPIRED`, archiving did not revoke `PENDING` invitations, the disabled target could be its
      own emergency successor, and re-inviting an email failed because migration 0026 made the
      invitation target unique across all statuses (fixed by `pf-db` migration 0030, a partial
      unique index on `PENDING`). Disabled-user rejection: covered by proxy unit tests; the
      authenticated deployed integration was executed on 2026-12-12 for the disabled-user case with
      the production test identity (`evidence/disabled-user-deployed-verification-2026-12-12.md`); the
      first-login case remains deferred (see the proxy test item). `INCOME_BLOCKED`/`LEGACY_NO_USER`: N/A, the legacy income path was retired.
- [x] Verify rows written by legacy after the initial backfill are assigned by the cutover
      delta backfill, and verify no `INC_` row has null `USER_ID` before applying constraints.
- [x] Mark the historical `LEGACY_ONLY` JWT-blocking/legacy-income transition checks as N/A after API-Key retirement and final `USER_ONLY`.
      transition, and JWT/legacy behavior after switching to `USER_ONLY`.
- [x] Mark the pre-`NOT NULL`/FK rollback test as historical/N/A after the constraints were applied; post-constraint recovery is `INCOME_BLOCKED` followed by `USER_ONLY` forward-fix.
      verifying it rejects both JWT and `LEGACY_NO_USER`, checking that every `INC_` row
      belongs to the legacy owner, then deploying legacy income and setting `LEGACY_ONLY`.
      After a pre-constraint rollback, verify that re-cutover repeats the complete step-8
      sequence, including `INCOME_BLOCKED`, delta backfill, and the null-ownership check.
      After constraints are enforced, verify legacy rollback is prohibited and recovery uses
      `INCOME_BLOCKED` followed by forward-fix with `USER_ONLY`.
- [x] Publish sanitized evidence and update the coordination Issue.

## Delivery order

1. Implement the approved identity, registration gate, status/introspection, and ownership
   decisions.
2. Implement `USR_` schema and grants.
3. Deploy `pf-svc-user` without enabling income sharing, and deploy the dedicated Cloud Run
   Job plus Cloud Scheduler outbox schedule.
4. Deploy `pf-svc-gateway-proxy`; configure API Gateway as its only invoker and keep
   introspection application-internal, not published through API Gateway.
5. Restrict backend services to the proxy identity, use public proxy liveness and native
   private backend probes, and update Postman/reference consumers for JWT with bounded
   API-Key compatibility. Keep JWT income blocked; `REFERENCE_ONLY` consumers remain
   reference-scoped and `INCOME_ONLY` is limited to the existing income client.
6. Require legacy-owner Google login and run the initial backfill while `USER_ID` remains
   nullable and income stays in `LEGACY_ONLY`.
7. Migrate and validate the existing income client to send Google JWT user context while
   income remains blocked for JWT under `LEGACY_ONLY`; configure runtime `AUTH_MODE=JWT|API_KEY`
   and retain the `INCOME_ONLY` key until constraints are complete.
8. Activate `INCOME_BLOCKED`, run the delta backfill for rows written after the initial
   backfill, verify no null ownership, deploy ownership-aware income, then switch to
   `USER_ONLY`.
9. Observe with the allowlist limited to the legacy owner; this is the rollback window while
   `USER_ID` remains nullable. After observation, add the FK as `NOT VALID` and validate it,
   add and validate a `USER_ID IS NOT NULL` CHECK, apply `NOT NULL` using the validated CHECK,
   and drop the CHECK. From that point, recovery is only `INCOME_BLOCKED` followed by
   forward-fix with `USER_ONLY`; never route to legacy income.
10. Retire API Keys only after constraints are complete, validate reference isolation and
   cross-user denial, and complete the final rollout gate before expanding the allowlist.

## 9. Current validation evidence (2026-12-04)

Core production rollout evidence is complete and sanitized. No token, credential, personal
identity payload, or secret value is stored in this record.

### Database and ownership

- Legacy owner JIT provisioning succeeded through the public gateway; visible workspaces: `0`.
- Verified local owner: exactly one `USR_USER`, status `ACTIVE`.
- Initial income backfill completed for all owned tables (ten, per the evidence of the cutover; this line originally said eleven).
- Post-backfill verification: `total_null_user_id=0`.
- `pf-db` migration `0028_enforce_income_user_ownership` applied successfully after using
  the temporary migration role; the role was then removed.
- The temporary migration credential file was removed from the local workspace.

### Runtime and authentication

- `pf-svc-gateway-proxy`: revision `00025-qpw`, Identity Platform audience configured,
  `USER_CONTEXT_REQUIRED=true`, Firebase token verification enabled.
- `pf-svc-user`: revision `00004-6k8`, private introspection/JIT path operational.
- `pf-svc-income`: `AUTH_MODE=USER_ONLY`; `PF_SVC_API_KEY` binding removed.
- `pf-svc-reference`: JWT-authenticated global reference health returned `200`; its
  `PF_SVC_API_KEY` binding was also removed.
- Income and reference requests without JWT returned `401`.
- Authenticated income and reference health requests returned `200` after cold start.
- Secret Manager secret `PF_SVC_API_KEY` was deleted after both service bindings were removed.

### Automated and service checks

- `pf-svc-user`: `11 passed` with the local PostgreSQL integration runtime, including outbox
  claim concurrency and self-deactivation persistence coverage.
- `pf-svc-gateway-proxy`: `5 passed`; ruff passed.
- `pf-svc-income`: `599 passed, 1 skipped` in the full local suite; ownership integration and
  template isolation tests passed, and coverage reached `100%` with the local PostgreSQL
  runtime. Rancher Desktop required `TESTCONTAINERS_RYUK_DISABLED=true` for Testcontainers.
- Income/reference production smoke checks passed for authenticated and unauthenticated paths.
- The Postman collection contains the approved user/workspace/membership/invitation requests,
  the OAuth PKCE/Identity Platform helper, and the automatic refresh guard. OpenAPI coverage
  passed (`reference expected=19/postman=22`; `income expected=27/postman=29`), and the exact
  read-only GCP smoke passed with `24 requests` and `0 failures` using a temporary authenticated
  environment. The Postman smoke runner excludes workspace-resource requests unless a disposable
  workspace fixture is explicitly supplied.
- GCP verification confirms `pf-svc-user-identity-outbox` and
  `pf-svc-user-identity-outbox-minute` are deployed and operational; Scheduler-triggered
  executions return `200` and completed batches emit the sanitized completion event.

### Correction (2026-12-11)

Two statements above were not accurate and are corrected here; the original text is kept for
history.

- `pf-svc-income`: `AUTH_MODE=USER_ONLY` was never present in the Cloud Run environment (it
  contains only the database URL, the reference URL, and an HTTP proxy variable) and had no
  runtime effect: the user-context gate was defined and unit-tested but never installed in
  the application. Isolation in production rested on `pf-svc-gateway-proxy`
  (`USER_CONTEXT_REQUIRED=true`) and Cloud Run IAM. The "income/reference requests without JWT
  returned `401`" results came from the proxy, not from income.
- Ownership was not enforced in the income data layer: transactional repositories were built
  without a user id, several deletes and updates selected by id without a user filter, and some
  inserts omitted the NOT NULL `USER_ID`. Template writes also failed with a 500 on real
  PostgreSQL. Read-only production logs showed no income writes and no 5xx responses between
  2026-12-03 and the fix, so no cross-user mutation is known to have occurred; this is the
  absence of evidence, not proof.

Fixes, all merged and deployed on 2026-12-11:

| Change | Repository | Result |
| --- | --- | --- |
| Ownership scoping, strict user-id dependency, ORM NOT NULL | `pf-svc-income` PR #65 | Every owned-table read, lock, update, delete, and insert is scoped; foreign ids return `404` |
| Fail-closed user-context middleware, `AUTH_MODE` removed | `pf-svc-income` PR #66 | Missing or invalid context returns `401`; non-`ACTIVE` returns `403` |
| Schema reference synchronized with migrations 0026-0029 | `pf-db` PR #53 | Real-database tests can load the final schema |
| Local runners send the trusted headers | `pf-postman` PR #32 | Local direct calls keep working |
| Retired API key removed from docs | `pf-svc-reference` PR #40 | Documentation matches the code |

- The cross-user smoke of 2026-12-05 returned the owner's real payroll period identifiers to the
  secondary identity (recorded in `evidence/production-cutover-2026-12-05.md` and remediated that
  day), so cross-user **read** exposure existed in production before the fixes below, in addition
  to the mutation gap described above.

Evidence: `evidence/income-ownership-enforcement-2026-12-11.md`. Follow-ups outside this
record: IMP-034 (per-user uniqueness of employer names and template ids) and the IAM cleanup of
extra invokers on `pf-svc-income` and `pf-svc-reference`.

### Current blockers and next steps

1. Complete the remaining lifecycle and rollback evidence: self-deactivation end-to-end,
   deep administrator-transfer concurrency, invitation expiry/archival denial, and the
   pre-constraint `INCOME_BLOCKED` rollback matrix. These are the remaining runtime gates.
2. Complete formal health/probe, audit-event, billing/MAU, and API-contract documentation where
   the checklist still requires explicit evidence.
3. Retain the merged Postman smoke-runner fixture fix from PR #23 and the sanitized OpenAPI/smoke results in the coordination evidence.
4. Reclassify historical or no-longer-applicable legacy rollback checks as `N/A` after review;
   do not pretend a post-constraint legacy rollback can still be executed.
5. Publish the final sanitized evidence and close IMP-021 only after the remaining gates above
   are either completed or explicitly approved as deferred/N/A.

The outbox infrastructure, production ownership cutover, Postman authentication helper,
OpenAPI coverage, and exact read-only smoke are complete. IMP-021 remains open for the
remaining lifecycle, rollback, documentation, and final evidence gates.

## 10. Postman authentication promotion plan

The Postman OAuth helper is a client-tooling change and must be promoted independently from
backend authentication enforcement. It must not be treated as a reason to widen the production
registration allowlist or bypass the rollout gates.

### Non-production first

Implement and validate the helper only in a local or non-production environment using:

```text
Google Sign-In
  -> OAuth 2.0 Authorization Code with PKCE
  -> Google ID token
  -> Identity Platform accounts:signInWithIdp
  -> Firebase/Identity Platform ID token
  -> local pf-svc-user-token variable
```

The helper must use the Postman callback `https://oauth.pstmn.io/v1/callback`, keep OAuth client
configuration and Firebase Web API keys environment-specific, and never commit tokens, client
secrets, raw production payloads, or generated authorization values. The collection must not
mistake a Google access token, service-account token, API key, or unexchanged custom token for
the Firebase/Identity Platform ID token required by the gateway.

Non-production acceptance requires checking `aud`, `iss`, `email_verified`, `sub`, and `exp`,
then validating expiry/refresh, allowlist rejection, disabled-user rejection, cross-user denial,
and authenticated reference/income requests. Token values must not appear in logs, exported
collections, workflow inputs, or committed environment files.

### Production promotion

After non-production acceptance, keep the production GCP environment on manual secret-token
entry first. Run read-only smoke checks with the authorized legacy owner only; do not expand the
production allowlist. Confirm that reference and income reject API Keys and require the
Identity Platform JWT, and confirm that the helper returns an Identity Platform token whose
claims target the production project `coreassistant-474022`.

Only after that observation gate passes may the helper be enabled for production Postman. Use a
separate production OAuth client and production Firebase Web API key, with the same Postman
callback registered for that client. Never share non-production client configuration or token
values with production. Keep the production token in a local Postman secret variable; do not
store it in the collection or repository.

The final production gate requires successful non-production and production read-only smoke
checks, token claim and expiry validation, unknown-user/disabled-user rejection, cross-user
isolation evidence, review of request correlation and logs for secret leakage, and sanitized
evidence attached to the coordination Issue. Allowlist expansion remains an explicit follow-up
approval, not an automatic consequence of enabling the helper.

The Postman promotion and runtime evidence are now complete. IMP-021 remains open for the
remaining self-deactivation/admin-transfer lifecycle tests, invitation expiry/archival checks,
rollback/N/A reconciliation, formal probe/audit/billing/API documentation, and final Issue/Project
coordination closeout.

## 11. Acceptance review (2026-12-11)

The product-owner gate reviewed every artifact and evidence file against the ten acceptance criteria
of the brief. Verdict: **approved with conditions; the improvement may reach Released, never
Closed** (`Closed` means ended without a release; this work was released).

| Criterion | Verdict |
| --- | --- |
| 1 boundary, contracts, Identity Platform | Met |
| 2 transactional membership and administrator invariants | Met (migration 0030 read back from Neon on 2026-12-12) |
| 3 ownership without nulls | Met |
| 4 user-scoped income | Met with accepted risk, only since 2026-12-11 (PRs #65 and #66) |
| 5 reference stays global | Met |
| 6 authentication on every business endpoint | Met |
| 7 proxy provisioning and fail-closed | Met with accepted risk: the deployed first-login check is deferred (the disabled-user case was verified in production on 2026-12-12) |
| 8 transition policy and rollback | **Not met as written**: the staged policy and `AUTH_MODE` were never built; the outcome is acceptable because the constraints are applied and no owner is null |
| 9 tests defined before coding | Met only after the fact |
| 10 Postman contract | Met with gaps (collection ordering, retired `pf-svc-api-key`) |

Conditions before Released: this plan and the `main` branch carry the latest evidence and the
deferral decision (pending the merge of the closeout pull requests); the `INCOME_BLOCKED` recovery
text is reconciled (done in this change); the owner explicitly accepts the deviations of criteria 8
and 9 (done on 2026-12-12, below; the production allowlist entry of the test identity, which the brief
did not provide for, was revoked and no longer applies); the stale tracking (status lines, index,
manifest, roadmap) is corrected (done in this change); and a read-only check that migration 0030 and
its index exist in Neon is recorded (done on 2026-12-12).

**Owner acceptance (2026-12-12).** The owner was first asked to accept three items together (the
criterion 8 deviation, the criterion 9 deviation, and the production allowlist entry of the test
identity) and answered that some had to be resolved first, so nothing was recorded then. The owner
chose to resolve the allowlist entry by self-deactivating the test identity and revoking its entry (both
done, below). Once that was done, the owner explicitly accepted the two remaining deviations:
**criterion 8** (the staged transition policy and `AUTH_MODE` were never built; recovery is a rollback
to the previous Cloud Run revision or a forward fix, as described in the implementation amendment of
`recommendation.md`) and **criterion 9** (the tests were defined and run after the fact, with the
related defects found and fixed). The owner did not accept anything beyond those two items; the
residual risks below remain accepted only as stated and are tracked as follow-ups. The owner chose to self-deactivate
the production test identity through the deployed path, which also produces the missing disabled-user
evidence. That was executed on 2026-12-12: deactivation returned `204` and the same token was then
rejected with `403` on a user route and on a business route, with no request reaching income
(`evidence/disabled-user-deployed-verification-2026-12-12.md`). At the owner's request its
registration-allowlist entry was then revoked in production (one row; the production allowlist now has a
single active entry, the legacy owner); its disabled user row remains for audit.

Residual risks, ranked: (1) any identity allowed to invoke a backend can act as any user (tracked as
IMP-036); (2) per-user uniqueness (IMP-034); (3) disabled-user rejection was verified once in production on 2026-12-12 with one account and is
otherwise unit-tested, with up to 60 seconds of residual access through the status cache, and the
first-login check is still deferred (IMP-039); (4) no isolated multi-user
end-to-end run (production's second identity was disabled and its allowlist entry revoked on
2026-12-12, so the production allowlist now holds only the legacy owner) (IMP-039); (5) the claim of no cross-user
writes between 2026-12-03 and 2026-12-11 rests on the absence of log evidence, not proof; (6) cold
start of 21 to 28 seconds against the 60-second gateway deadline (IMP-038); (7) the legacy
`pf-api-gateway` invoker on the proxy service (IMP-035); (8) migration 0030 was originally not read back from Neon (read back on 2026-12-12, so this
risk is closed). None blocks Released with one real user and closed registration; risks 1 to 4 block widening
the allowlist (IMP-040).

Follow-up improvements: IMP-034, IMP-035, IMP-036, IMP-037, IMP-038, IMP-039, and IMP-040.

## 12. Technical acceptance review (2026-12-12)

The technical-lead gate did not exist when IMP-021 was released. It was applied afterwards, as a
retrospective review, by a read-only agent that adopted the technical-lead role definition (the agent was
not yet registered in the session). Verdict: **approved with conditions**, in disagreement with the
product-owner review, which found nothing blocking: three conditions were blocking. Four of its
findings were verified in the code before they were recorded.

Blocking conditions and their status:

1. **The proxy failed open by default.** `USER_CONTEXT_REQUIRED` defaulted to `false`, production set it
   to `true`, and for `reference` the proxy is the only control; revisions `00026` and `00027` ran
   without it. Fixed in `pf-svc-gateway-proxy` PR #43 (authentication mandatory in code, with no
   switch), merged and deployed on 2026-12-12 as revision `00040`; verified through the gateway
   (`401` without a token, `200` on `/health`) and in `evidence/rollback-safe-revisions-2026-12-12.md`.
2. **`pf-svc-user` does not implement `X-Request-ID`**, while this plan listed it as delivered. The plan
   statement is corrected (section 3). The gap itself stays open against the ecosystem rule and is
   tracked by IMP-031.
3. **The recovery "previous Cloud Run revision" is unsafe for income** below revision `00078` (data
   scoping) and below `00080` (fail-closed middleware). Recorded, with the minimum for each component,
   in `evidence/rollback-safe-revisions-2026-12-12.md`.

Follow-ups found by the review that have no owner or priority yet (decision reserved for the owner):

- Add to IMP-036: any identity with invoker rights can forge the authentication-time header and
  irreversibly deactivate the legacy owner through `pf-svc-user`, which does not check the status
  header; project-level operator roles can invoke the backends too.
- `pf-svc-user`: invitation acceptance reads `email` and `email_verified` from the request body and
  binds to the email stored at first login, not to the email of the verified JWT as the brief states;
  acceptance does not lock the workspace and can race with archiving; leaving a workspace and
  emergency archival do not revoke pending invitations; accepting again after leaving is a silent
  no-op.
- Proxy: the status cache hit re-checks the status but not the user id.
- `pf-db`: the `downgrade` of migrations 0026 and 0027 drops tables and columns without a guard,
  contrary to the recommendation that no rollback may delete users or financial records; the
  `AGENTS.md` of `pf-db` describes the migration process inconsistently (automatic apply on merge
  versus a separate controlled operation) and omits `pf-svc-user` from its consumers.
- Gateway configurations are applied by hand from the route map and have already drifted once (the
  lost deadline); a drift check has no owner.
- `INC_MV_PAY_SUMMARY` is read by period id only; safe by inference because the ids come from owned
  periods, not proven.
- The outbox completion event carries no counts, so the Identity Platform disable and revoke of the
  deactivated test identity was not individually confirmed.
- Whether the owner's production period identifiers should be scrubbed from the cutover evidence
  (integers of a private database; no credentials).

Closure note (2026-12-29, from `IMP-044`, merged via pf-db PR 61 and pf-base PR 173; `IMP-044` itself is accepted with conditions and not released): the `pf-db` follow-up above (unguarded `downgrade` of
migrations 0026 and 0027, inconsistent `pf-db` migration documentation, `pf-svc-user` missing from the
consumers) is resolved. Both downgrades now refuse with an explicit message when rows exist and change
nothing (pf-db PR 61); a disposable-PostgreSQL check runs in the pull-request `check` job; the `pf-db` docs
describe only the GitHub Actions `migrate` job to Neon and list `pf-svc-user`; the root `AGENTS.md` row
lists it too (pf-base PR 173). Evidence: `records/IMP-044-migration-downgrade-safety/plan.md`.
