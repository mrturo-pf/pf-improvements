# Plan: pf-sheets workload authentication

Date: 2026-12-12

Status: not started; provisional until the `IMP-029` design is approved

Level: L

## Slices

- [ ] Confirm the live state: the macro's base URL, its Apps Script logs, and whether a trigger exists.
- [ ] Adopt the principal and scope defined by the `IMP-029` design for the export operation.
- [ ] Implement the workload credential flow in `pf-sheets` and keep the credential out of git.
- [ ] Update `pf-sheets` documentation and the Postman assets; remove the `X-API-Key` description.
- [ ] Validate end to end against the deployed gateway; publish sanitized evidence and update the coordination Issue.
