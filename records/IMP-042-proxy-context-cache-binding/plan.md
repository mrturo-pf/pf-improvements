# Plan: proxy context cache binding

Date: 2026-12-12

Status: accepted; merged and deployed on 2026-12-12 (proxy PR #44, revision `00041-llv`); both acceptance gates approved with conditions, which are resolved below; close and release recorded by the owner's approval of the follow-up placement

Level: L

Repository: `pf-svc-gateway-proxy` only. No migration and no route, header, or schema contract change; the only external dependency is the `pf-svc-user` introspection field `identity_uid`.

## Slices

- [x] S0. Re-verify the gap (`main.py:53`, `:137-146`, `:203-220`; recorded in the recommendation).
- [x] S1. Prerequisite (tech conditions B3 and B4; evidence recorded 2026-12-12 in the change log, read-only commands run by the main session at the owner's request): confirm the deployed `pf-svc-user` returns `identity_uid` (commit that added it, and the live revision). Blocks the merge, not the tests.
- [x] S2. test step: failing tests in `tests/test_proxy.py`.
- [x] S3. implementation: the fix in `src/pf_svc_gateway_proxy/main.py` and the `AGENTS.md` contract line.
- [x] S4. Validation, independent review, technical and product acceptance gates (both approved with conditions).
- [x] S5. Merge, deploy and B5 smoke recorded; the coordination Issue update and the IMP-029 notice follow the close.

## S2. Tests first (test step; file: `tests/test_proxy.py` only)

Helper change (not a weakening): the fake `post` returns `{"identity_uid": <requested identity_uid>, **introspection_payload}`, so the default mirrors the real service. It also supports an explicit flag to omit `identity_uid` (an override alone cannot express a missing field). `test_user_context_cache_hits_and_expires` is not modified; it stays valid only while the clock is read on lookup when an entry exists plus once on write, and the fix keeps that rule.

Must fail before the fix:

1. `test_cache_never_serves_invalid_user_id`: parametrized `user_id` in `None`, `0`, `-1`, `True`, `"42"`, `4.2` with `status: ACTIVE`. Two calls for the same subject both return `403` and context `None`; two introspection calls (not cached).
2. `test_cache_hit_uses_current_token_auth_time`: the same `sub`, tokens `fresh` (`auth_time` 2000) then `old` (1000), within the TTL. The second context has `X-PF-Auth-Time` `"1000"` and the same user id; one introspection call (the hit is preserved). Add the reverse order.
3. `test_introspection_subject_mismatch_is_rejected_and_not_cached`: parametrized over a different `identity_uid`, missing, null, a case variant, and a whitespace-padded uid. Each returns `502` with `{"detail": "User authentication rejected."}`; the cache stays empty; the second call introspects again. A non-string or missing `status` is also `502`, not cached, and tested.
   - `test_rejected_introspection_logs_reason_code_only`: a `user_introspection_invalid` event with the fixed `reason` appears and no uid, user id, claim, or body is logged.
4. `test_cache_entry_for_another_subject_is_not_used`: plant a `_CachedUser` entry under one subject's key whose `subject` is another. The request re-introspects and returns the right user id.

Regression guards (pass before and after):

5. `test_cache_is_isolated_by_subject`: subject A gets its id, then subject B gets its own, then subject A again from the cache.
6. `test_disabled_user_cached_hit_still_rejected`: `DISABLED` with a valid id; two calls both `403`; one introspection call.
7. `test_outage_after_expiry_fails_closed`: a valid hit, then the clock passes the expiry and the transport errors: `502`, context `None`.

Exit: tests 1 to 4 fail on the current code; 5 to 7 and all existing tests pass. Report the output. (Test 4 references the new `_CachedUser` name, so it also fails by name until the fix; the tester notes that.)

## S3. Fix (implementation; files: `src/pf_svc_gateway_proxy/main.py`, `AGENTS.md`)

- Add a frozen `_CachedUser(subject: str, user_id: int, status: str, expires_at: float)`; type `_user_context_cache: dict[str, _CachedUser]` (same name).
- Hit: entry present, `expires_at > _monotonic()` (one read), and `entry.subject == claims["sub"]`; otherwise treat it as a miss. Then `user_id >= 1` and `status == "ACTIVE"`, else `403`. Build the context from the entry plus `auth_time` from the current claims.
- Miss, after a 200: `identity_uid` must equal `sub`, else `502`, not cached; `user_id` must be an `int`, not a `bool`, and `>= 1`, else `403`, not cached; `status` must be a `str`. Then cache (one `_monotonic()` read; the bound expression unchanged) and return `403` if not `ACTIVE`.
- Add one log event `user_introspection_invalid` with `request_id`, `backend_host`, and a fixed `reason` (`identity_missing`, `identity_mismatch`, `invalid_user_id`, `invalid_status`); never log values.
- Unchanged: the signature and return type of `_user_context`, JWT checks, outage and non-200 handling, the TTL expression, and the existing log events. No logging of tokens, claims, or ids.
- `AGENTS.md` Contracts (the user-context bullet): "The cache is keyed by the verified subject and holds only subject, user id, and status, each re-checked on a hit; an introspection result is cached only when its `identity_uid` matches the subject and its user id is a positive integer; `X-PF-Auth-Time` always comes from the current token."
- Forbidden: other files, the TTL, JWT validation, new dependencies, the `IMP-029` workload branch.

## S4. Validation

```bash
uv run ruff check src tests
uv run pytest -q
```

CI required checks: `Validation / Test & lint`, `Validation / Build & security scan`, `Documentation language`, `docs-links / Documentation links`. The independent review also checks that `/user/internal/*` still returns `404`, `X-API-Key` is still excluded, and `X-Request-ID` is unchanged.

## S5. Rollout and rollback

1. S1 is confirmed and recorded: sanitized evidence that the `pf-svc-user` revision serving 100% of traffic (not pinned) was built from a commit containing `identity_uid` in `IntrospectionResponse`, or an owner-run introspection that lists only the response field names (owner decision on which evidence).
2. Record `gcloud run services describe` for the proxy: traffic 100% on latest, and the latest revision name as the rollback target (it must be `00040` or later).
3. Merge: the deploy workflow creates a new revision.
4. Confirm the new revision serves 100% of traffic. Then run the sanitized smoke test through the gateway: `/health` returns `200`, an unauthenticated request returns `401`, an authenticated user request returns `200` (this proves the deployed `pf-svc-user` sends a matching `identity_uid`). Only status codes are recorded. If the user route returns `502`, roll back at once.
5. Rollback (the owner operates it): shift traffic to the recorded revision, revert the PR, then `update-traffic --to-latest` (see the `IMP-029` contract section 9). Nothing to restore; the cache is in memory.

## Docs and Postman checklist

- [x] `pf-svc-gateway-proxy/AGENTS.md` (S3, merged with PR #44).
- N/A: proxy README, `docs/operations.md`, Postman, gateway route map.

## Definition of done

- Tests 1 to 7 pass; tests 1 to 4 were shown failing before the fix.
- Ruff and pytest are clean locally and in CI.
- The independent review returns READY; the technical and product acceptance gates are recorded.
- The deployed revision and the smoke result are recorded.
- The `IMP-029` Issue is told that condition C3 can be closed.

## Change log

- 2026-12-12: plan drafted from the recommendation; gap re-verified in code.
- 2026-12-12 recommendation gates: product review and technical review APPROVED WITH CONDITIONS (recorded in the recommendation). Done in this plan: B1 (test helper, test 3 cases, clock rule), B2 (log event and test). Open before merge: B3 and B4 (owner evidence), B5 (post-deploy smoke). Follow-ups before close: owners for the out-of-scope items (expired-entry eviction, `500` on an invalid `USER_CONTEXT_CACHE_SECONDS`, `500` on a non-JSON `200`, `pf-svc-user` `docs/api.md` for `identity_uid`), F2 (document last-write-wins), F3 (optional large `user_id` test).
- 2026-12-12 implementation: S2 test step added the failing tests (before the fix: 22 failed, 25 passed, 2 skipped; the failures are exactly the parametrized cases of tests 1-4; tests 5-7 and the F3 large-id guard passed). S3 implementation implemented the fix in `main.py` and the `AGENTS.md` contract line. After the fix: `uv run ruff check src tests` clean and `uv run pytest -q` 47 passed, 2 skipped (the opt-in deployed tests), run by the main session. independent review: READY, no High or Medium findings; Low notes: an unwrapped `AGENTS.md` line (fixed), redundant defensive checks on the hit path (accepted as defense in depth), a stale expired entry left after a rejection (the out-of-scope eviction gap). Decisions the plan did not fix: a null or absent `identity_uid` is logged as `identity_missing`; a non-string or different one as `identity_mismatch`; the new event uses warning level. Open before merge: B3 and B4 (owner evidence), then B5 after the deploy.
- 2026-12-12 B3 and B4 evidence (read-only `gcloud` and `git` commands; names only, no tokens or payloads):
  - **B4, proxy:** traffic is 100% on the latest revision (`latestRevision: true`, not pinned); the latest ready revision is `pf-svc-gateway-proxy-00040-lcm` (deployed 2026-12-12 03:41 UTC), which meets the `00040` or later rule and is the rollback target. The previous revision is `00039-65l`; revisions `00028` to `00039` are safe only with `USER_CONTEXT_REQUIRED=true`, so `00040` is the target.
  - **B3, `pf-svc-user`:** 100% of traffic is on revision `pf-svc-user-00016-8vm` (deployed 2026-12-12 01:04 UTC). Its image digest is tagged in Artifact Registry with commit `9fa5ee03fc21b935de9a06112c06dde90a25006d`, the head of `pf-svc-user` `main` (PR #31). That commit's `api_types.py` declares `identity_uid: str` in the introspection response (line 30), and the commit that added the field (`9904fdd`, 2026-12-02) is an ancestor of it (`git merge-base --is-ancestor`). Conclusion: the serving `pf-svc-user` revision returns `identity_uid`, so the proxy fix will not cause `502` for valid users on this ground. The exact field value is equal to the requested subject by construction (reader evidence), and B5 (the post-deploy authenticated smoke) is still the decisive live check.
  - **Note, not blocking:** the `pf-svc-user` traffic entry names revision `00016-8vm` without `latestRevision: true` (the proxy's has it), so it is pinned to that revision. It is also the latest ready one, so it is current, but a later `pf-svc-user` deploy might not take traffic until it is restored with `update-traffic --to-latest`; the same pinned-traffic trap as in the `IMP-029` contract section 9. Worth a follow-up check before any `pf-svc-user` deploy.
- 2026-12-12 merge, deploy and B5: PR #44 in `pf-svc-gateway-proxy` was merged (merge commit `899bed6`); the `CI / Validation` and `CI / Deploy to Cloud Run` runs succeeded. Revision `pf-svc-gateway-proxy-00041-llv` (deployed 2026-12-12 16:56 UTC) serves 100% of traffic (`latestRevision: true`, not pinned); the rollback target stays `00040-lcm`. B5 smoke through the gateway, status codes only: `GET /health` `200`; `GET /income/payroll` without a token `401`; `GET /reference/monetary-units` without a token `401`; `GET /income/payroll` with the owner's user token (Postman) `200`, which proves the deployed `pf-svc-user` returned an `identity_uid` equal to the token subject and the fix does not reject a valid user. The authenticated call took about 15 s (cold start, within the 60 s gateway deadline); no response payload or token is recorded here.
- 2026-12-12 technical acceptance: technical review APPROVED WITH CONDITIONS. B1-B5 met (B3 met in substance: pf-svc-user traffic pinned to the verified current revision 00016-8vm, proven live by B5); AC1-AC5 met by tests/test_proxy.py:311-675 (AC3 "missing" by construction, main.py:224); no test weakened; rollback target 00040-lcm sufficient. Blocking before close: owners for the section 11 out-of-scope items (F1), plan checklist/brief status/IMP-029 C3 notice updated (checklist and brief done; the C3 notice follows the product acceptance gate). Follow-ups: restore pf-svc-user traffic to latest and record its identity_uid rollback floor (>= 9904fdd); confirm the 899bed6 tree equals cabc360 (checked below); optional absent/false user_id test cases.
- 2026-12-12 merge tree check (technical follow-up F-c): `git diff cabc360 899bed6` in `pf-svc-gateway-proxy` is empty, so the merged tree equals the reviewed commit.
- 2026-12-12 product acceptance: product review APPROVED WITH CONDITIONS. AC1-AC5 met (tests 1-7; B5 authenticated gateway smoke 200 on 00041-llv at 100%); D2 recent-auth on /me/deactivate and D1/D3 closed; no user-visible regression; zero cost. Blocking before close: section 11 follow-ups registered with owners (proposed: proxy eviction and 500 items -> IMP-036 full scope, not its first cut; pf-svc-user docs/api.md `identity_uid` -> IMP-031 part 1; pending the owner's confirmation), merge tree check recorded (done), S4/S5 ticked (done), IMP-029 C3 closed with the new proxy rollback floor 00041-llv (done in the IMP-029 plan). Follow-up: restore pf-svc-user traffic to latest and record its identity_uid rollback floor (>= 9904fdd) before its next deploy (IMP-031 part 1).
- 2026-12-12 follow-up placement (owner agreed with the product owner's proposal): the proxy eviction and the two `500` items are registered as deferred notes in the `IMP-036` plan (full scope, not the first cut); the `pf-svc-user` `docs/api.md` `identity_uid` entry and the precondition about the pinned `pf-svc-user` traffic and the rollback floor (`9904fdd` or later) are registered in the `IMP-031` plan, slice 1. The owner restores the `pf-svc-user` traffic with `update-traffic --to-latest` (a production write, run by the owner); until then the `IMP-031` precondition covers it. Optional absent or `false` `user_id` test cases stay optional. With this, the blocking conditions of both acceptance gates are resolved.
- 2026-12-12 `pf-svc-user` traffic restored: on the owner's explicit order the main session ran `gcloud run services update-traffic pf-svc-user --to-latest`; `spec.traffic` now shows `latestRevision: true` at 100% (current revision `00016-8vm`), so the traffic is no longer pinned. Post-change gateway checks, status codes only: `/health` `200`, `/income/payroll` without a token `401`. The `IMP-031` rollback-floor precondition (`9904fdd` or later) remains.
- 2026-12-12 correction: the `pf-svc-user` pinned-traffic concern recorded above (technical note, follow-up placement, and the `--to-latest` restore) was a false alarm. The shared deploy workflow moves traffic to each new revision by name on every deploy (`update-traffic --to-revisions=<revision>=100`), so a named-revision `spec.traffic` is its normal state and does not block a deploy; `pf-svc-reference` showed the same form while its newest revision (`00046-64l`) served 100%. The restore was harmless and no `IMP-031` precondition remains for traffic. The pinned-traffic trap of the `IMP-029` contract section 9 applies only to the proxy, which deploys with its own `deploy.yml` and keeps `latestRevision: true`. The `identity_uid` rollback floor (`9904fdd` or later) for `pf-svc-user` still stands.

