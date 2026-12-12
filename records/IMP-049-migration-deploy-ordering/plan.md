# Plan: migration and deploy ordering

Date: 2026-12-12

Status: not started; provisional until the recommendation is approved

Level: L

Effort estimate: not estimated; depends on the chosen enforcement.

## Dependencies

- Same-repository order in `pf-db`: `IMP-044`, then `IMP-032`, then this item, then `IMP-047`, then `IMP-034`.
- The first service whose schema and code change together is the natural proof; none is pending today.

## Slices

- [ ] Re-verify how migrations and service deploys are triggered on one merge, and whether a service can receive traffic first.
- [ ] Write the recommendation (`pf-thinker`): enforcement options, the protected-environment decision, cost, and rollback; run the product and technical gates.
- [ ] Implement the chosen check and the environment settings.
- [ ] Demonstrate the blocked deploy on a disposable setup; update the `pf-db` `AGENTS.md` and CI docs.
- [ ] Publish sanitized evidence and update the coordination Issue.
