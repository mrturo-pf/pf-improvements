# Gateway proxy test and IAM evidence

Date: 2026-12-09
Scope: `pf-svc-gateway-proxy` unit coverage, Cloud Run IAM, and deployed route smoke checks.

## Automated unit validation

Executed from `modules/pf-svc-gateway-proxy`:

```text
uv run pytest
11 passed

uv run ruff check src tests
All checks passed
```

The suite explicitly covers:

- request IDs and safe header forwarding;
- `X-Forwarded-Authorization` JWT verification and `email_verified` claims;
- first-login/JIT payload and proxy service-token headers;
- missing JWT fail-closed behavior;
- disabled local users;
- unknown/rejected identities;
- user-service outage fail-closed behavior;
- cache hit and expiry refresh;
- user business forwarding and unpublished introspection.

## Cloud Run IAM validation

Read-only `gcloud run services get-iam-policy` output for `pf-svc-user` contains exactly:

```text
role: roles/run.invoker
member: serviceAccount:pf-svc-gateway-proxy@coreassistant-474022.iam.gserviceaccount.com
```

The gateway proxy runtime service account is also configured as:

```text
pf-svc-gateway-proxy@coreassistant-474022.iam.gserviceaccount.com
```

No API Gateway service account or unrelated runtime identity is granted invoker access to
`pf-svc-user`.

## Deployed route smoke validation

Against `https://pf-svc-88uq0qjn.uc.gateway.dev`:

```text
GET /user/workspaces
HTTP 401
{"code":401,"message":"Jwt is missing"}

POST /user/internal/v1/identity/introspect
HTTP 404
{"code":404,"message":"The current request is not defined by this API."}
```

The first result proves the published user business route reaches JWT enforcement. The second
proves the private introspection endpoint is not an API Gateway route.

## Remaining evidence boundary

An authenticated deployed first-login/disabled-user integration requires a valid test Identity
Platform JWT and an approved test identity. No such token or test identity was available for this
read-only validation, so the plan check remains open for that final production-like integration
scenario rather than treating an unauthenticated `401` as equivalent evidence.

## Continuation runbook

The next session must complete these steps before changing the plan item to `[x]`:

1. Obtain or refresh the local `identity-platform-web-api-key` Postman secret. The previous local
   `accounts:signInWithIdp` attempt returned `HTTP 400: API key not valid`; no Firebase ID token
   was produced.
2. Use the documented local OAuth/PKCE flow in `postman/README.md` and the Postman Authentication
   folder to exchange the short-lived Google OAuth credential. Keep the resulting ID token only
   in the local secret environment; never print, commit, or paste it into chat or CI inputs.
3. Run an authenticated read-only request to `GET https://pf-svc-88uq0qjn.uc.gateway.dev/user/workspaces`
   with the resulting `pf-svc-user-token`. Record only HTTP status, response shape, and correlation
   ID; do not record email addresses, UIDs, workspace payloads, or tokens.
4. Use a separately approved non-owner test identity for the first-login/JIT case. Confirm the
   first authenticated request provisions the local user and returns the expected empty initial
   workspace state, or record the stable rejection if the identity is not allowlisted.
5. Use a separately approved identity already marked `DISABLED` for the disabled-user case. Confirm
   the gateway rejects it before forwarding to the business backend. Do not disable the legacy owner
   or any real user as a test.
6. Append sanitized results to this evidence file and only then change the plan check to `[x]`.

The current unit, IAM, unauthenticated route, and unpublished-introspection evidence is sufficient
for the partial implementation but not for the authenticated deployed integration gate.

## Continuation attempt

A local validation rerun on 2026-12-09 confirmed:

```text
uv run pytest: 11 passed
uv run ruff check src tests: All checks passed
```

The local Postman environment was inspected without exposing values. The required
`identity-platform-web-api-key`, Google OAuth credential, and `pf-svc-user-token` variables were
all empty, so no Identity Platform exchange was attempted in this continuation. The authenticated
first-login and disabled-user gates remain blocked pending an approved API key and separately
approved test identities.
