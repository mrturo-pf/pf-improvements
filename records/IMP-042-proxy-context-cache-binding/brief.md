# Brief: proxy context cache binding

Date: 2026-12-12

Status: proposed; authorization pending

Level: L

Type: security

Scope: Make the proxy's user-context cache hit re-check the user id as well as the status, so a cached entry can only be used for the identity it was created for.

## Objective

Make the proxy's user-context cache hit re-check the user id as well as the status, so a cached entry can only be used for the identity it was created for.

## Non-objectives

- No change to the cache lifetime (at most 60 seconds) or to the fail-closed behavior when the user service is unavailable.
- No change to JWT validation.

## Affected repositories

`pf-svc-gateway-proxy`

## Current behavior

- Reported by the retrospective technical review of IMP-021 (a read-only agent; code references are in `records/IMP-021-multi-user-workspaces/plan.md` section 12). Re-verify each point in the code as the first step of the plan. On a cache hit, the proxy re-checks the user's status but not the user id, so a cached entry is not bound to the identity it was created for.
- The status cache is the reason a disabled user keeps access for up to 60 seconds; that behavior is accepted and unchanged.

Discovered in: `records/IMP-021-multi-user-workspaces/plan.md section 12 (technical acceptance review)`.

## Constraints

- Keep the change small: one repository, no contract change.
- Tests first, in the proxy's test suite.

## Acceptance criteria

1. A cache entry can only be used for the identity (subject and user id) it was created for, with a test where a different identity does not reuse it.
2. Behavior for a valid user is unchanged, including the 60-second bound and the fail-closed outage behavior.
