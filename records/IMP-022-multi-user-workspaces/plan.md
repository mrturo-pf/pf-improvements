# Plan: multi-user identity and workspaces

Date: 2026-12-01  
Status: implementation authorized; implementation pending  
Level: L

## 1. Approved authorization and contracts

- [ ] Open the coordination Issue and record affected repositories and dependencies.
- [x] Approve Identity Platform as the authentication authority, the stable `uid` subject
      claim, and `pf-svc-gateway-proxy` as the user-context propagation component.
- [ ] Inventory and approve the health/operational endpoints that may remain unauthenticated;
      all business endpoints default to authentication required.
- [x] Select Google Sign-In as the only initial provider and exclude email/password, SMS,
      SAML, OIDC federation, and other providers from the initial release.
- [x] Keep registration closed during rollout; the allowlist contains only the legacy owner
      until ownership-aware income observation completes. Open registration and adding other
      allowlist identities require a later validation decision.
- [ ] Confirm the applicable Identity Platform free-tier/MAU limits and project billing
      configuration before enabling production traffic.
- [ ] Define the compatibility window and removal plan for legacy API Key authentication;
      update reference consumers and Postman before enforcing JWT-only access. API Keys must
      not select or authorize an end user's records.
- [ ] Define the `pf-svc-gateway-proxy` to `pf-svc-user` private status/introspection
      contract, service identity/IAM, trusted context propagation, and a maximum 60-second
      cache. API Gateway itself provides JWT validation only; it does not perform custom
      authorization callouts or decision caching.
- [ ] Restrict `pf-svc-gateway-proxy` Cloud Run invoker permission to the API Gateway
      service account; restrict `pf-svc-income`, `pf-svc-reference`, and protected
      `pf-svc-user` business routes to the proxy service identity.
- [ ] Define the disable flow: update `USR_USER`, disable the Identity Platform user, revoke
      refresh tokens, and reject disabled context at the proxy/backends.
- [x] Approve logical user deactivation; physical deletion and automatic income ownership
      transfer are not part of the initial release.
- [ ] Confirm the canonical legacy single-user owner and evidence for the income backfill;
      this is an implementation fact, not a change to the approved ownership policy.
- [ ] Define API contracts for profile lookup/self-deactivation, workspace, invitation,
      membership, and administrator operations; user creation remains internal JIT only.
- [ ] Define audit events without storing tokens or sensitive identity payloads.
- [x] Document that Identity Platform tenants, if enabled later, are not PF workspaces and
      cannot replace `USR_WORKSPACE` membership.

## 2. Database design in `pf-db`

- [ ] Create `USR_USER`, `USR_WORKSPACE`, `USR_WORKSPACE_MEMBER`,
      `USR_WORKSPACE_INVITATION`, and `USR_REGISTRATION_ALLOWLIST` with documented keys,
      unique subject/membership/invitee-email rules, invitation status, approval lifecycle,
      indexes, timestamps, and identifier-length compliance. Invitations store normalized
      invitee email, not `USER_ID`; pending invitations do not count toward workspace invariants.
- [ ] Add uniqueness for identity subjects, workspace/user membership pairs, and normalized
      registration-allowlist emails.
- [ ] Define invitation TTL as 7 days and lazy expiry on acceptance; scheduled cleanup is
      optional and not required for correctness.
- [ ] Normalize allowlist emails by trimming surrounding spaces and converting to lowercase;
      do not remove dots or plus suffixes. Verify workspace invitations do not grant
      registration approval; registration uses the separate normalized-email allowlist.
- [ ] Define allowlist revocation as blocking only new registration; it must not deactivate
      an existing `USR_USER`.
- [ ] Implement transaction-safe creation, invitation, acceptance, exit, promote, demote,
      removal, and archival rules; workspace creation makes the creator the first member and
      administrator atomically. Self-join is not enabled initially. Archival revokes all
      pending invitations and acceptance for archived workspaces is rejected.
- [ ] Prove that a workspace cannot exist without a member or administrator, including
      concurrent membership changes and administrator removal.
- [ ] Add dedicated runtime grants for `pf-svc-user`; do not reuse owner/migration roles.
- [ ] Define the staged income constraint migration in `pf-db`: add the ownership column as
      nullable before cutover, then apply the physical FK with `ON DELETE RESTRICT` and
      `NOT NULL` only after the ownership-aware observation window. Do not use cascading
      deletion across domains.
- [ ] Load the legacy owner's normalized email as the first active
      `USR_REGISTRATION_ALLOWLIST` entry without storing a password or provider secret.
- [ ] Require the legacy owner to complete Google Sign-In with `email_verified=true`, resolve
      the canonical `uid`, and define/test the initial income ownership backfill while
      `USER_ID` remains nullable. Stop on ambiguity.
- [ ] Document rollback boundaries and migration ordering. Legacy rollback is allowed only
      before applying the `NOT NULL`/FK constraint phase; after constraints are enforced,
      use `INCOME_BLOCKED` followed by forward-fix with `USER_ONLY` because legacy income
      cannot write `USER_ID`.

## 3. New `pf-svc-user`

- [ ] Create the independent service repository and local `AGENTS.md`.
- [ ] Implement just-in-time user provisioning and workspace CRUD with authorization checks;
      workspace creation makes the creator the first member and administrator. Workspace
      deletion means archival; physical deletion is not part of the initial release.
- [ ] Implement self-deactivation only with an explicit confirmation field and
      `auth_time` no older than 5 minutes; workspace-admin endpoints cannot deactivate users,
      and no system-admin API role exists in this release. Document future reactivation as
      the only recovery.
- [ ] Implement membership invitation/acceptance by normalized email without a user-search
      endpoint or registration-status disclosure; return generic responses and require the
      invitee's verified JWT email to match the invitation exactly before acceptance.
      Expose the private user-status/introspection operation for `pf-svc-gateway-proxy` use.
- [ ] Reject last-member and last-administrator removal with stable API errors; require
      administrator transfer or explicit workspace archival when deactivating a sole
      member/admin. When multiple workspaces are affected, lock them in ascending workspace
      ID order to avoid deadlocks.
- [ ] Add health, error, correlation, logging, and API documentation consistent with the
      ecosystem contracts. Do not implement reactivation in the initial release.
- [ ] Add unit, repository, API, concurrency, and contract tests.

## 4. `pf-svc-gateway-proxy` implementation

- [ ] Read and revalidate the user JWT from `X-Forwarded-Authorization`; use
      `X-Apigateway-Api-Userinfo` only as API Gateway metadata, never as the sole identity
      proof.
- [ ] Invoke `pf-svc-user`'s idempotent JIT upsert/introspection operation and propagate its
      allowlist decision and user status; the proxy must not implement allowlist or insert
      logic. Unknown identities are rejected, existing lifecycle state is never modified,
      and an unavailable `pf-svc-user` fails closed without forwarding the request.
- [ ] Implement the maximum 60-second ACTIVE/DISABLED cache, including cache expiry and
      fail-closed behavior when status cannot be refreshed.
- [ ] Emit `LEGACY_NO_USER` only for the dedicated legacy API Gateway consumer/key; arbitrary
      API Keys are rejected. Keep income policy configuration separate from proxy code:
      `INCOME_BLOCKED` during rollback checks, `LEGACY_ONLY` during the safe legacy window,
      and `USER_ONLY` after ownership deployment.
- [ ] Generate the trusted internal user context and invoke protected backends with the
      proxy service identity; reject forged or malformed contexts.
- [ ] Route `pf-svc-user` business endpoints through the proxy while keeping introspection
      private to the proxy service identity and separate from user-facing routes.
- [ ] Add proxy unit, cache, token-header, JIT-provisioning, outage, IAM, and integration
      tests, including first-login and disabled-user scenarios.
- [ ] Expose backend health through the proxy or configure authenticated health checks;
      direct public backend health endpoints are not allowed after IAM restriction.

## 5. `pf-svc-income` migration

- [ ] Inventory every `INC_` table and endpoint and classify its user ownership requirement.
- [ ] Add required user references and migration/backfill support for every income entity,
      keeping `USER_ID` nullable through initial backfill, cutover, and observation.
- [ ] Require verified Identity Platform user context on create, read, update, delete,
      import, and prediction flows.
- [ ] Ensure cross-user identifiers cannot bypass ownership filters.
- [ ] Explicitly reject workspace-only authorization and workspace sharing in this phase.
- [ ] Add positive same-user and negative cross-user authorization tests.
- [ ] Update `docs/api.md`, fixtures, and deployment configuration.
- [ ] Before ownership-aware income is deployed, deploy configurable `LEGACY_ONLY` policy:
      block JWT contexts from income and allow `LEGACY_NO_USER` only for the dedicated legacy
      consumer/key. With ownership-aware income, switch to `USER_ONLY` and reject legacy.
- [ ] During `INCOME_BLOCKED`, run a delta backfill for rows written by legacy after the
      initial backfill; verify no `INC_` row has null ownership before opening `USER_ONLY`.
- [ ] Deploy ownership-aware income, open `USER_ONLY`, and observe with the allowlist frozen
      to the legacy owner; this is the real rollback window while `USER_ID` remains nullable.
- [ ] After observation, apply constraints in `pf-db`: add the FK as `NOT VALID`, validate
      it, add a `USER_ID IS NOT NULL` CHECK as `NOT VALID`, validate the CHECK, apply
      `SET NOT NULL` using the validated CHECK, and drop the CHECK. From this point, legacy
      rollback is prohibited.

## 6. Postman contract and validation

- [ ] Add approved `pf-svc-user` requests for profile lookup/self-deactivation with explicit
      confirmation, workspace, invitation/acceptance, exit, and administrator operations,
      following deterministic collection ordering; do not add a direct create-user request.
- [ ] Add sanitized LOCAL/GCP environment placeholders without credentials or personal data.
- [ ] Add same-user income coverage and isolated cross-user denial coverage in the correct
      Postman validation tier; do not put mutating cases in the read-only smoke subset.
- [ ] Verify OpenAPI-to-Postman coverage and run the repository's JSON/diff checks.
- [ ] Keep reference requests free of user/workspace variables and context.

## 7. Reference migration and future-sharing boundaries

- [ ] Migrate existing reference consumers to JWT while retaining a bounded API-Key compatibility
      window; enforce JWT-only access only after consumer validation.
- [ ] Verify `pf-svc-reference` endpoints and `REF_` tables remain global and unchanged.
- [ ] Add no workspace columns or foreign keys to current reference data.
- [ ] Record future financial-table sharing as a separate design decision when tables exist.
- [ ] Define whether future tables support user ownership, workspace ownership, or both.

## 8. Validation and release

- [ ] Run schema migration tests against a disposable database.
- [ ] Test workspace invariants under concurrent invitation/acceptance/exit/admin operations.
- [ ] Test disabling a user who is sole admin across multiple workspaces, locking affected
      workspaces in ascending workspace ID order to avoid deadlocks.
- [ ] Test registration rejection for unknown/unverified Google emails and acceptance for
      allowlisted verified emails; test legacy-owner first-login provisioning.
- [ ] Test self-deactivation without confirmation or recent `auth_time` is rejected and
      confirmed self-deactivation preserves ownership without a reactivation endpoint.
- [ ] Test zero-workspace users and many-workspace users.
- [ ] Test a workspace with one member/admin and a workspace with multiple admins.
- [ ] Verify any business request without valid authentication fails closed; verify income
      requests additionally reject missing or mismatched user ownership context.
- [ ] Verify one user cannot read or mutate another user's income data.
- [ ] Verify reference requests require authentication but do not require user/workspace
      context or alter the global `REF_` data scope; verify `LEGACY_NO_USER` cannot reach
      income in `USER_ONLY` or reach user/workspace operations. Verify it is allowed for the
      dedicated legacy income client only in `LEGACY_ONLY`.
- [ ] Run integration, API, Postman, health, and rollback checks in dependency order.
- [ ] Verify invitation expiry, archival revocation, archived-workspace acceptance denial,
      disabled-user rejection, and that `INCOME_BLOCKED` rejects both JWT and `LEGACY_NO_USER`
      traffic.
- [ ] Verify rows written by legacy after the initial backfill are assigned by the cutover
      delta backfill, and verify no `INC_` row has null `USER_ID` before applying constraints.
- [ ] Verify JWT income blocking in `LEGACY_ONLY`, legacy-only income access during
      transition, and JWT/legacy behavior after switching to `USER_ONLY`.
- [ ] Before the `NOT NULL`/FK constraint phase, test rollback by setting `INCOME_BLOCKED`,
      verifying it rejects both JWT and `LEGACY_NO_USER`, checking that every `INC_` row
      belongs to the legacy owner, then deploying legacy income and setting `LEGACY_ONLY`.
      After a pre-constraint rollback, verify that re-cutover repeats the complete step-7
      sequence, including `INCOME_BLOCKED`, delta backfill, and the null-ownership check.
      After constraints are enforced, verify legacy rollback is prohibited and recovery uses
      `INCOME_BLOCKED` followed by forward-fix with `USER_ONLY`.
- [ ] Publish sanitized evidence and update the coordination Issue.

## Delivery order

1. Implement the approved identity, registration gate, status/introspection, and ownership
   decisions.
2. Implement `USR_` schema and grants.
3. Deploy `pf-svc-user` without enabling income sharing.
4. Deploy `pf-svc-gateway-proxy`; configure API Gateway as its only invoker and protect
   proxy introspection/business routes with separate IAM/application boundaries.
5. Restrict backend invokers to the proxy, expose authenticated health through the proxy,
   and update Postman/reference consumers for JWT with bounded API-Key compatibility. Keep
   JWT income blocked and permit `LEGACY_NO_USER` only for the existing income client.
6. Require legacy-owner Google login and run the initial backfill while `USER_ID` remains
   nullable and income stays in `LEGACY_ONLY`.
7. Activate `INCOME_BLOCKED`, run the delta backfill for rows written after the initial
   backfill, verify no null ownership, deploy ownership-aware income, then switch to
   `USER_ONLY`.
8. Observe with the allowlist limited to the legacy owner; this is the rollback window while
   `USER_ID` remains nullable. After observation, add the FK as `NOT VALID` and validate it,
   add and validate a `USER_ID IS NOT NULL` CHECK, apply `NOT NULL` using the validated CHECK,
   and drop the CHECK. From that point, recovery is only `INCOME_BLOCKED` followed by
   forward-fix with `USER_ONLY`; never route to legacy income.
9. Retire API Keys, validate reference isolation and cross-user denial, and complete rollout
   observation.
