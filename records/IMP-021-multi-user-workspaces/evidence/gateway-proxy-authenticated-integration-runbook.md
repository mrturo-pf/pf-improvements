# Gateway proxy authenticated integration runbook

Date: 2026-12-09
Scope: final authenticated first-login/JIT and disabled-user validation for `pf-svc-gateway-proxy`.

## Current state

The proxy implementation and local tests are complete:

```text
uv run pytest
11 passed, 2 skipped

uv run ruff check src tests
All checks passed
```

The two skipped tests are in `modules/pf-svc-gateway-proxy/tests/test_deployed_integration.py`.
They require approved deployed test identities and are intentionally opt-in.

Do not mark the IMP-021 plan item complete until both deployed integration scenarios pass.

## Prerequisites

### 1. Valid Identity Platform Web API key

Obtain the Web API key for Identity Platform project `coreassistant-474022` from an approved
operator through one of these locations:

- Google Cloud Console → Identity Platform → application/web configuration; or
- Firebase Console → project settings → General → Web API key.

The previous key returned `HTTP 400: API key not valid`. Replace it; do not repeatedly retry the
same invalid key.

Keep the new key only in the local ignored Postman environment or as a Postman secret variable:

```text
identity-platform-web-api-key=<local-only-value>
```

Never put the key in chat, commits, issues, evidence, CI inputs, or logs.

### 2. Fresh Google OAuth credential

From the `postman/` directory, run the interactive OAuth/PKCE bootstrap:

```bash
python3 scripts/google-oauth-pkce-bootstrap.py
```

Copy the generated local `access_token` only into the active Postman environment variable:

```text
google-oauth-access-token=<local-only-value>
```

In Postman, run:

```text
Authentication / Exchange Google OAuth credential
```

The exchange must create local secret values for:

```text
pf-svc-user-token
pf-svc-user-refresh-token
pf-svc-user-token-expires-at
```

The Google OAuth access token is only an input to the exchange. It is not the Identity Platform
JWT expected by the gateway.

### 3. Approved test identities

Prepare two separate, non-production test identities:

#### First-login/JIT identity

- Google test account, not the legacy owner.
- Verified email.
- Explicitly present in `USR_REGISTRATION_ALLOWLIST`.
- Not already present in `USR_USER`.
- Allowed to produce an Identity Platform JWT.

Expected behavior:

```text
GET /user/workspaces -> HTTP 200
```

The identity should be provisioned as `ACTIVE` with an initially empty workspace list.

#### Disabled-user identity

- Separate Google test account.
- Already present in `USR_USER`.
- Explicitly set to `DISABLED`.
- Must not be the legacy owner or another real user.

Expected behavior:

```text
GET /user/workspaces -> HTTP 401 or HTTP 403
```

The request must be rejected before business forwarding.

### 4. Network access

Run the validation from an approved network or an approved authenticated corporate proxy.
Do not bypass the corporate proxy with tunnels or by disabling security controls.

First verify that the request reaches the gateway rather than a corporate proxy:

```bash
curl -i https://pf-svc-88uq0qjn.uc.gateway.dev/user/workspaces
```

Without a JWT, the expected response is `401`. A `407 Proxy Authentication Required` means the
request did not reach the gateway and the network prerequisite is still unresolved.

## Execute the deployed integration tests

Keep all token values only in the current shell. Do not enable shell tracing and do not print them.

```bash
cd modules/pf-svc-gateway-proxy

export PF_GATEWAY_INTEGRATION_URL="https://pf-svc-88uq0qjn.uc.gateway.dev"
export PF_GATEWAY_FIRST_LOGIN_TOKEN="<approved-first-login-id-token>"
export PF_GATEWAY_DISABLED_TOKEN="<approved-disabled-user-id-token>"

uv run pytest tests/test_deployed_integration.py -rs
```

Expected result:

```text
2 passed
```

Then run the complete local validation:

```bash
uv run pytest
uv run ruff check src tests
```

## Record sanitized evidence

Only after the two deployed tests pass, append the following information to
`gateway-proxy-test-and-iam-2026-12-09.md`:

- test name and HTTP status;
- general response shape;
- correlation/request ID;
- first-login provisioning result or stable rejection reason;
- disabled-user rejection result;
- confirmation that no business backend was reached for the disabled identity.

Never record:

- access tokens, ID tokens, refresh tokens, or API keys;
- email addresses or Identity Platform UIDs;
- complete response payloads;
- workspace or financial data;
- raw authorization headers.

Finally, change the corresponding IMP-021 plan item to `[x]` only when the authenticated
first-login and disabled-user integration evidence is complete. Do not commit or push unless an
explicit repository workflow instructs you to do so.
