# Safe rollback revisions

Date: 2026-12-12
Scope: the minimum safe revision or configuration to roll back to for each component, recorded to
satisfy a blocking condition of the technical acceptance review of IMP-021. Read-only inspection of
the deployed revisions and gateway configurations; nothing was changed.

This artifact contains no credentials, tokens, or identity data.

## Why this matters

The recovery that actually exists for IMP-021 is rolling a service back to a previous Cloud Run
revision, or a forward fix (see the implementation amendment in `recommendation.md`). Rolling back
past the revision that introduced an access control silently reopens that hole, so "the previous
revision" is not always safe.

## Results

| Component | Safe minimum | Why, and what is unsafe |
| --- | --- | --- |
| `pf-svc-income` | revision `00078` for data scoping; revision `00080` or later for the fail-closed middleware | PR #65 (every owned-table operation scoped by the trusted user id) merged at 22:50 UTC on 2026-12-11 and revision `00078` was created at 22:56; PR #66 (fail-closed user-context middleware) merged at 23:16 and revisions `00079` and `00080` were created at 23:20 (`00080` serves traffic). Revisions `00077` and earlier allow cross-user update and delete by id and serve requests without a user context. |
| `pf-svc-gateway-proxy` | revision `00028` or later | `USER_CONTEXT_REQUIRED=true`, the Identity Platform audience, and the user-service URL are present from `00028` (2026-12-09). Revisions `00026` and `00027` had no `USER_CONTEXT_REQUIRED`, so the proxy forwarded requests without a token. `pf-svc-gateway-proxy` PR #43 (authentication mandatory in code, with no variable) deployed as revision `00040` (created 2026-12-12 03:41 UTC, after the 03:40 merge), which no longer has `USER_CONTEXT_REQUIRED` in its environment; from `00040` the denial holds by construction. Revisions `00028` to `00039` stay safe only because each carries the variable set to `true`, so after a rollback check that it is still there. Verified after the deploy: an unauthenticated request through the gateway returns `401` on the user, income, and reference routes, and `/health` returns `200`. |
| `pf-svc-user` | the current revision or the one before it | No access-control regression was found in the recent revisions, but revisions before `00016` carry the four lifecycle defects fixed in `pf-svc-user` PR #31 (for example, re-inviting an email returns a server error). Older revisions were not inspected. |
| API Gateway configuration | `full-proxy-pf-svc-api-20261203-no-v1-auth` or later | JWT security on the user routes (`identity_platform`) exists from that configuration. `20261129` has no user routes and the API-key security, and `20261203` and `20261203-no-v1` have no JWT security. The backend deadline exists only in `20261212-deadline`; configurations before it return `504` on the first request after idle (see `ordered-end-to-end-run-2026-12-11.md`). |
| Database schema | do not go below migration `0028` | The ownership constraints are applied; there is no supported way back to legacy income. The `downgrade` of `0030` is guarded and aborts without changing data if duplicates exist. The `downgrade` of `0026` and `0027` drop the `USR_` tables and the `USER_ID` columns without any guard and must never be run against production (see the amendment in `recommendation.md`). |

## How to roll back

A Cloud Run rollback is a manual traffic move to the chosen revision. A gateway rollback is
`gcloud api-gateway gateways update` pointing at a retained configuration; configurations are applied
by hand from the route map, so the retained list above is the source of truth. Every merge to a
service's `main` deploys automatically, so a rollback must be followed by holding or reverting the
change that caused it, otherwise the next merge redeploys it.

## Not verified

The revision lists were read for the services named above; the content of the revisions was inferred
from their creation times against the merge times of the pull requests and from their environment
variables, not by diffing images.
