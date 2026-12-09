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
