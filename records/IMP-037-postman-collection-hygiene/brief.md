# Brief: postman collection hygiene

Date: 2026-12-11

Status: proposed; authorization pending

Level: M

Type: tooling

Scope: Bring the Postman assets in line with the repository's own rules and the retired authentication: sort every item array alphabetically, remove the unused `pf-svc-api-key` variable and its injection, and drop the stale text claiming the gateway validates `X-API-Key`.

## Objective

Bring the Postman assets in line with the repository's own rules and the retired authentication: sort every item array alphabetically, remove the unused `pf-svc-api-key` variable and its injection, and drop the stale text claiming the gateway validates `X-API-Key`.

## Non-objectives

- No change to requests, assertions, or environment URLs beyond the cleanup.
- No new Postman requests whose only purpose is to show errors.

## Affected repositories

`pf-postman`

## Current behavior

- The top-level items are not sorted: `pf-svc-reference` precedes `pf-sheets`, against the repository's ordering rule.
- The variable `pf-svc-api-key` remains in both environments and the collection variables, and the sync and smoke workflows and `configure-github-secrets.sh` still inject it; no request header uses it.
- The collection description still says the gateway validates `X-API-Key` where applicable, although the API key was retired.

Discovered in: `records/IMP-021-multi-user-workspaces/evidence/ordered-end-to-end-run-2026-12-11.md (Remaining follow-ups)`.

## Constraints

- Re-sorting must be a dedicated change: it moves large blocks and produces a large diff.
- Do not remove a secret binding before confirming nothing reads it.

## Acceptance criteria

1. Every `item` array is sorted alphabetically, case-insensitively, as `AGENTS.md` requires, and a check enforces it.
2. `pf-svc-api-key` and its injection are removed, or documented as still required with the consumer named.
3. The description no longer claims `X-API-Key` validation.
4. The collection, both environments, and the smoke runners still validate (`jq empty`, coverage check, smoke dry runs).
