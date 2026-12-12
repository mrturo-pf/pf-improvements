# Brief: gateway config drift check

Date: 2026-12-12

Status: proposed; authorization pending

Level: M

Type: operations

Scope: Detect when the live API Gateway configuration differs from the checked-in route map, and document how a configuration is applied and rolled back, so a drift like the one found during IMP-021 cannot persist unnoticed.

## Objective

Detect when the live API Gateway configuration differs from the checked-in route map, and document how a configuration is applied and rolled back, so a drift like the one found during IMP-021 cannot persist unnoticed.

## Non-objectives

- No move to another gateway product or to infrastructure as code (that belongs to the platform improvements).
- No change to routes or security as part of this item.

## Affected repositories

`pf-svc-common`, `pf-svc-gateway-proxy`

## Current behavior

- **Verified during IMP-021:** the gateway `pf-svc` is updated by hand: an API config is created from the OpenAPI route map with `gcloud api-gateway api-configs create` and the gateway is pointed at it. The first attempt failed because the backend service account was not passed (the default service account does not exist); it had to be read from the previous configuration.
- **Verified:** drift happened. The checked-in route map differed from the live configuration in 43 of 48 paths (it still required the retired API key), and every configuration created from 2026-12-03 onward lacked the backend `deadline` that the first configuration had, so the first request after idle returned `504`. It was repaired by `pf-svc-common` PRs #79 and #80.
- No check detects this kind of drift, and the apply and rollback procedure and the configuration naming are not documented.

Discovered in: `records/IMP-021-multi-user-workspaces/evidence/ordered-end-to-end-run-2026-12-11.md (the lost deadline) and plan.md section 12`.

## Constraints

- Prefer free tooling and a read-only check; no standing cost.
- The check must not need broader permissions than read access to the gateway configuration.

## Acceptance criteria

1. A read-only check compares the checked-in route map with the active gateway configuration (paths, security, backend address and audience, deadline) and fails on any difference.
2. The check runs in CI or in a documented release checklist.
3. The apply and rollback procedure, including the backend service account and the retained configurations, is documented in `pf-svc-common`.
4. Sanitized evidence shows the check passing on the current configuration and failing on an induced difference.
