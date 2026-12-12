# Plan: global reference write authorization

Date: 2026-12-12

Status: not started; provisional until the `IMP-029` design is approved

Level: L

## Slices

- [ ] Re-verify the unprotected write routes and list every route that writes global reference data.
- [ ] Apply the principal and write scope defined by the `IMP-029` design in the proxy, deny by default.
- [ ] Enforce the scope in `pf-svc-reference` and document the error contract in `docs/api.md`.
- [ ] Update the Postman assets; validate that an ordinary active user is denied on every write route.
- [ ] Publish sanitized evidence and update the coordination Issue.
