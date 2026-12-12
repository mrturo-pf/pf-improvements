# Recommendation: proxy context cache binding

Date: 2026-12-12

Status: approved by the owner on 2026-12-12 with the product and technical conditions (B3, B4, B5 before merge or acceptance)

Product-review: APPROVED WITH CONDITIONS (2026-12-12): worth doing now at roadmap order 2, alongside IMP-029 Phase A and before Phase B; scope wider than the brief is justified (D2 auth time on /me/deactivate); zero cost. Blocking: brief objective and AC1 corrected and AC3-AC5 added (done); deployed pf-svc-user identity_uid confirmed by the owner and recorded (S1) and the rollback revision recorded before merge. Follow-up: owners for the section 11 out-of-scope items before close.

Tech-review: APPROVED WITH CONDITIONS (2026-12-12): design sound (subject-bound frozen entry, validate before caching, current-token auth time, exact identity_uid == sub, int-not-bool user_id >= 1); no fail-open transition. Blocking: B1 test helper supports an absent identity_uid, plus case/whitespace/null and non-string status cases, and the existing cache test stays unchanged (before S2, done in the plan); B2 reason-coded log event for a rejected introspection payload (before S3, done); B3 deployed pf-svc-user revision proven to return identity_uid with traffic unpinned (before merge); B4 proxy traffic on latest and rollback revision >= 00040 recorded, section 9 corrected (before merge); B5 new revision confirmed serving and an authenticated gateway smoke returning 200, otherwise immediate rollback (before acceptance). Follow-up: F1 owners for the out-of-scope items and the pf-svc-user docs; F2 document concurrent last-write-wins; F3 large user_id test.

Level: L

## 1. Executive recommendation

Keep the user-context cache keyed by the verified `sub`, but store only identity-bound data and check it on every hit. The cached entry becomes `_CachedUser(subject, user_id, status, expires_at)`. An introspection result is cached only after `identity_uid` equals the token subject and `user_id` is a positive integer. A hit re-checks the subject, the user id, and `ACTIVE`. `X-PF-Auth-Time` is always taken from the current token, never from the cache. One repository (`pf-svc-gateway-proxy`), no public contract change.

Rejected alternatives:

- Key by a hash of the raw token: binds auth time too, but multiplies introspection calls on every token refresh, stops sharing a subject's status across its sessions, and keeps token-derived material in memory. The chosen option gives the same binding without that.
- Add email to the key: `pf-svc-user` identifies users by `identity_uid` only (`persistence.py:157-160`); email would only add misses.

The brief's wording ("a different identity reuses an entry") is narrower in fact: the key is the verified `sub`, so a different subject cannot read another's entry. That stays as a regression test. The defects are on the hit path (section 2).

## 2. Current-code evidence (`pf-svc-gateway-proxy/src/pf_svc_gateway_proxy/main.py`)

- Every request fully verifies the Identity Platform token and requires `sub`, `email`, and `email_verified` (`:114-136`). The cache only skips introspection.
- The key is `claims["sub"]` (`:137`, `:209`). The value is the full forwarded context plus an expiry (`:53`, `:204-213`). The 60 s bound is `min(60, max(0, USER_CONTEXT_CACHE_SECONDS))` (`:212`).
- A hit checks only the status (`:138-146`). On a miss the entry is written before validation (`:209` before `:214`), with `str(payload.get("user_id"))` (`:205`).
- **D1:** a 200 with `ACTIVE` and a missing, `0`, `true`, negative, or string id is cached and forwarded on the next hit (`"None"`, `"0"`, `"True"`). Negative and string ids already pass the miss check. Backends reject these downstream, so today this is defense in depth, not a proven bypass.
- **D2:** `X-PF-Auth-Time` from the token that filled the cache is served to every token of that subject for up to 60 s. Its only consumer is the recent-auth check (300 s) of the irreversible `POST /me/deactivate` (`pf-svc-user/src/user_service/api.py:118-139`).
- **D3:** the response's `identity_uid` (`pf-svc-user/src/user_service/api_types.py:27-33`) is ignored.
- An outage returns `502` and is never cached (`:168-190`); a non-200 returns `401`/`502` (`:197-202`).

## 3. Placement

`_user_context` in `main.py` only. Signature and return type unchanged, so the `IMP-029` Phase B workload branch, which never touches the cache (`IMP-029` `contract.md` section 3), merges after this change without conflict.

## 4. Contracts

- Public routes, headers, Postman: unchanged.
- Upstream dependency (existing, now enforced): the introspection 200 body contains `identity_uid` equal to the requested subject, an integer `user_id >= 1` (not a boolean), and a string `status`.
- Downstream headers: `X-PF-User-ID` is always a positive integer string; `X-PF-Auth-Time` is always the current token's `auth_time`.

## 5. Error matrix

| Case | Before | After | Cached |
| --- | --- | --- | --- |
| Valid, `ACTIVE` | forwarded | forwarded | yes |
| Valid id, not `ACTIVE` | `403` | `403` (unchanged) | yes (unchanged) |
| `ACTIVE`, invalid `user_id` (missing, null, 0, negative, bool, string, float) | `403` on a miss only for missing, null, 0, false, then forwarded on a hit; forwarded on both calls for negative, string, float, `true` | `403` "User is not active." every time | no |
| `identity_uid` missing or different from `sub` | forwarded | `502` "User authentication rejected." | no |
| Cached entry whose subject differs from `sub` | n/a | treated as a miss | replaced |
| Hit with a different token of the same subject | first token's auth time | current token's auth time | n/a |
| Transport or token failure, non-200 | `502` / `401` | unchanged | no |

The cache is per-instance memory and resets on every deploy; no transactions or locks are involved.

## 6. Sequencing and ownership

One repository. Prerequisite: the deployed `pf-svc-user` returns `identity_uid`, verified before merge because a merge to `main` deploys (`.github/workflows/deploy.yml:3-6`); otherwise every user gets `502`. `IMP-042` merges before `IMP-029` Phase B (tech condition C3).

## 7. Test strategy

Tests first in `tests/test_proxy.py`, failing before the fix: an invalid `user_id` on a hit; the current token's auth time on a hit; an identity mismatch not cached; a planted entry with a foreign subject. Regression guards that pass before and after: subject isolation, a disabled user cached, an outage after expiry, and the existing hit and expiry test. The fake introspection response echoes the requested `identity_uid`, like the real service. `tests/test_deployed_integration.py` stays opt-in and is not run by agents.

## 8. Documentation sync

`pf-svc-gateway-proxy/AGENTS.md` Contracts: describe the binding. The proxy has no `docs/api.md`; README, `docs/operations.md`, Postman, and the gateway route map are unchanged.

## 9. Rollout, observability, rollback

- A merge to `main` deploys a new Cloud Run revision; caches start empty.
- One new log event, `user_introspection_invalid`, with `request_id`, `backend_host`, and a fixed `reason` (`identity_missing`, `identity_mismatch`, `invalid_user_id`, `invalid_status`). It never logs the uid, the user id, the claims, or the body. Without it, a deployed `pf-svc-user` that lacks `identity_uid` would show as a silent `502`.
- Rollback: revert the PR, or route traffic to the revision recorded immediately before the deploy, which must be `00040` or later (revisions `00028` to `00039` are safe only while they carry `USER_CONTEXT_REQUIRED=true`; `00026` and `00027` failed open and are never a target; see the `IMP-021` rollback-safe revisions evidence). If traffic is pinned, the pinned-traffic trap of the `IMP-029` contract section 9 applies: the smoke test would hit the old revision, so confirm first that the new revision serves 100%. After a shift, restore with `update-traffic --to-latest`. No data to restore.

## 10. Cost

No infrastructure cost; introspection calls for valid users are unchanged (invalid payloads are no longer cached, so they re-introspect, which is only possible with a faulty user service). Doing nothing is cheaper but leaves D2 on an irreversible operation.

## 11. Decision and approvals

Decision: cache keyed by subject with identity-bound entries. Pending: product and technical gates; confirmation that the deployed `pf-svc-user` returns `identity_uid`; user approval.

Known limitation (documentation only, F2): concurrent misses for one subject are last-write-wins, so an older `ACTIVE` response can briefly overwrite a newer `DISABLED` one, inside the accepted 60-second window.

Out of scope: cache lifetime, JWT validation (including revocation), fail-closed outage behavior, eviction of expired entries, `500` on an invalid `USER_CONTEXT_CACHE_SECONDS` or a non-JSON 200, and the `pf-svc-user` documentation of `IntrospectionResponse` (follow-ups, unowned).
