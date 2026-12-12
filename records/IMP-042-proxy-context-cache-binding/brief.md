# Brief: proxy context cache binding

Date: 2026-12-12

Revised: 2026-12-12 (code re-verification and product gate)

Status: approved by the owner on 2026-12-12; merged and deployed (proxy PR #44); acceptance gates in progress

Level: L

Type: security

Scope: Bind each cached user context in the proxy to the verified subject, re-check subject, user id, and status on every hit, take `X-PF-Auth-Time` from the current token, and cache only introspection results whose `identity_uid` equals the subject and whose user id is a positive integer.

## Objective

Make the proxy's user-context cache identity-bound: an entry is used only for the subject it was created for, an invalid or mismatched introspection result is never cached or forwarded, and the recent-auth signal sent to backends always comes from the current token.

## Non-objectives

- No change to the cache lifetime (at most 60 seconds) or to the fail-closed behavior when the user service is unavailable.
- No change to JWT validation.
- No public contract change; it enforces the existing `pf-svc-user` introspection field `identity_uid`.

## Affected repositories

`pf-svc-gateway-proxy`

## Current behavior

- Reported by the retrospective technical review of `IMP-021` (`records/IMP-021-multi-user-workspaces/plan.md` section 12). Re-verified in the code on 2026-12-12 (see the recommendation): the cache is already keyed by the verified `sub`, so another subject cannot read an entry. The defects are on the hit path:
  - **D1:** an introspection result with an invalid or missing user id is cached and then forwarded on a hit.
  - **D2:** the `X-PF-Auth-Time` of the token that filled the cache is served to every later token of that subject for up to 60 seconds. Its only consumer is the 300-second recent-auth check of the irreversible `POST /me/deactivate`.
  - **D3:** the `identity_uid` in the introspection response is never compared with the subject.
- The status cache is the reason a disabled user keeps access for up to 60 seconds; that behavior is accepted and unchanged.

Discovered in: `records/IMP-021-multi-user-workspaces/plan.md section 12 (technical acceptance review)`.

## Constraints

- Keep the change small: one repository, no public contract change.
- Tests first, in the proxy's test suite.
- A merge to `main` deploys, so the deployed `pf-svc-user` must be confirmed to return `identity_uid` before the merge (plan S1).
- Must merge before `IMP-029` Phase B touches `_user_context`.

## Acceptance criteria

1. A cache entry is used only for the subject it was created for (regression test).
2. Behavior for a valid user is unchanged, including the 60-second bound and the fail-closed outage behavior.
3. An invalid user id (missing, null, zero, negative, boolean, string, float) is never forwarded or cached.
4. A cache hit uses the current token's auth time.
5. An `identity_uid` that is missing or differs from the subject returns `502` and is not cached.
