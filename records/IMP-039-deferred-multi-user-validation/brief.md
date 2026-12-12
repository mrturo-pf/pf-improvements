# Brief: deferred multi-user validation

Date: 2026-12-11

Status: proposed; authorization pending

Level: L

Type: testing

Scope: Provide the multi-user evidence that IMP-021 deferred by owner decision: the authenticated deployed first-login and disabled-user checks through the gateway, and multi-user authorization, invitation, concurrency, and cross-user tests with independent identities in a place that does not require widening the production allowlist.

## Objective

Provide the multi-user evidence that IMP-021 deferred by owner decision: the authenticated deployed first-login and disabled-user checks through the gateway, and multi-user authorization, invitation, concurrency, and cross-user tests with independent identities in a place that does not require widening the production allowlist.

## Non-objectives

- No widening of the production registration allowlist to obtain this coverage.
- No change to the approved IMP-021 design.

## Affected repositories

`pf-base`, `pf-svc-gateway-proxy`, `pf-svc-user`, `pf-svc-income`, `pf-postman`

## Current behavior

- IMP-021 deferred, by explicit owner decision, two validations: the authenticated deployed first-login and disabled-user integration through the gateway (the proxy has 11 unit tests and 2 opt-in deployed tests in `tests/test_deployed_integration.py`, skipped), and multi-user authorization, invitation, concurrency, and cross-user tests in a non-production project.
- Compensating coverage that exists: real-PostgreSQL cross-user and ownership tests for income, lifecycle and invitation tests for `pf-svc-user`, the proxy unit tests, and a read-only production smoke with one user.
- Disabled-user rejection at the proxy was verified once in production on 2026-12-12 with the production test identity (self-deactivated: `403` at the proxy on a user route and a business route, no request reaching income; IMP-021 evidence `disabled-user-deployed-verification-2026-12-12.md`) and is otherwise unit-tested. A repeatable check needs disposable identities because self-deactivation is irreversible. A disabled user keeps access for up to 60 seconds (status cache). The first-login check is still not verified against the deployed chain.
- The production allowlist holds a single active entry, the legacy owner. The test identity used for earlier validations was self-deactivated and its allowlist entry revoked on 2026-12-12, so independent identities for further validation must come from somewhere other than the production allowlist.

Discovered in: `records/IMP-021-multi-user-workspaces/plan.md (deferred checks in sections 4 and 8)`.

## Constraints

- Obtaining independent identities must not require widening the production allowlist.
- Prefer the cheapest viable option: state the cost of an isolated project against controlled deployed checks.

## Acceptance criteria

1. The authenticated deployed first-login and disabled-user checks pass through the gateway with sanitized evidence, or the accepted alternative is recorded.
2. A multi-user run with independent identities exists in an environment that does not widen the production allowlist, or the chosen alternative and its risk are recorded.
3. The opt-in deployed tests and runbook are updated to the chosen approach.
