# Plan: pf-svc-user request correlation and membership authorization

Date: 2026-12-11

Status: implementation pending; owner decision required

Level: M

Related artifacts: [investigation](investigation.md) · [recommendation](recommendation.md)

Coordination: [pf-base#57](https://github.com/mrturo-pf/pf-base/issues/57)

## Gates

- [x] Findings confirmed against `pf-svc-user` source.
- [ ] Owner confirms the `leave` semantics for non-administrators.
- [ ] Owner chooses the single status for `WORKSPACE_ADMIN_REQUIRED`.
- [ ] Owner authorizes implementation.

## Slice 1 — Request correlation

Repository: `pf-svc-user`. Does not depend on the open decisions.

- [ ] Add the correlation middleware mirroring `pf-svc-reference` and `pf-svc-income`.
- [ ] Test: missing header, valid header, uppercase normalization, malformed,
      oversized, comma-separated and duplicate values.
- [ ] Test echo on success, handled errors, authentication failures and unhandled `500`.
- [ ] Test context cleanup across sequential requests and cancellation.
- [ ] Bind `request_id` in structured logs; test request start and completion share it.
- [ ] Propagate the ID unchanged on outbound calls and retries, with a stub test.
- [ ] Update `docs/api.md` (header, `400` response) and OpenAPI.
- [ ] Document `identity_uid` in the `IntrospectionResponse` of `docs/api.md` (the proxy now rejects an introspection result whose `identity_uid` is missing or differs from the token subject, `IMP-042`); a few lines, added here because this is the next `pf-svc-user` change.
- [x] Precondition of the deploy of this slice, traffic part: `pf-svc-user` traffic was pinned to a named revision (`spec.traffic` had no `latestRevision: true`); it was restored with `update-traffic --to-latest` on 2026-12-12 and verified (`spec.traffic` now has `latestRevision: true` at 100%, currently revision `00016-8vm`). Re-check it before the deploy in case it was pinned again. Record the rollback floor in the rollout notes: any rollback target must be built from commit `9904fdd` (2026-12-02) or later, because the proxy depends on `identity_uid`; an older revision makes the proxy return `502` for every user.

## Slice 2 — Membership authorization

Repository: `pf-svc-user`. Blocked by the two owner decisions.

- [ ] Add a member-locking helper that does not require administration.
- [ ] Use it in `leave`; keep the sole-member and last-administrator outcomes.
- [ ] Map `WORKSPACE_ADMIN_REQUIRED` to one status by error code.
- [ ] Tests: non-administrator leaves; sole member archives; last administrator is
      rejected; non-member gets `404`; the status is identical on every route.
- [ ] Update `docs/api.md` and `docs/test-matrix.md`.

## Slice 3 — Consumers and release

- [ ] Check `pf-postman` and `pf-svc-gateway-proxy` for assertions on the old statuses.
- [ ] Update the shared Postman collection if any request changes.
- [ ] Run the repository's documented validation.
- [ ] Deploy after the manual approval gate; verify health and one correlated request.
- [ ] Record sanitized evidence, then close the Issue and update the register.

## Validation

- [ ] Repository tests and quality gates pass.
- [ ] `docs/api.md` matches `GET /openapi.json`.
- [ ] No credentials, tokens or raw payloads appear in evidence.

## Rollback

Revert the affected slice and redeploy. Slices 1 and 2 ship separately.
