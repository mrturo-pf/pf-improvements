# Plan: postman collection hygiene

Date: 2026-12-11

Status: not started; provisional until the recommendation is approved

Level: M

## Slices

- [ ] Confirm that nothing reads `pf-svc-api-key` (workflows, scripts, secrets).
- [ ] Re-sort the collection in one dedicated change and add an ordering check.
- [ ] Remove the retired variable, its injection, and the stale description text.
- [ ] Run the repository validation and the smoke dry runs.
