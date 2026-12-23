# Plan: backend user-context trust model

Date: 2026-12-11

Status: not started; provisional until the recommendation is approved; first cut at Queue rank 16 since 2026-12-23 (brief Amendment 1, gates pending)

Level: L

## Deferred notes from IMP-042 (full scope, not the first cut)

Registered on 2026-12-12 from the `IMP-042` acceptance gates. Each fails closed and is bounded today (one user; the cache resets on every deploy). They matter before more users, so they belong to the full scope of this item (roadmap order 22), not to its first cut (order 11):

- [ ] Evict expired entries from the proxy user-context cache (`pf-svc-gateway-proxy`, `_user_context_cache`).
- [ ] Return a controlled error, not `500`, for an invalid `USER_CONTEXT_CACHE_SECONDS`.
- [ ] Return a controlled error, not `500`, for a `200` introspection body that is not JSON or not an object.

If the owner prefers, these can become one Level S proxy-hygiene item after `IMP-048` instead.

## Slices

- [ ] Investigate the current invokers and effective permissions of each backend, including project-level roles (read-only).
- [ ] Write the recommendation with options, cost impact, and rollout and rollback.
- [ ] Implement in dependency order (proxy, then backends) with a contract test at the integration boundary.
- [ ] Validate, publish sanitized evidence, and update the coordination Issue.
