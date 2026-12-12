# Plan: image reproducibility

Date: 2026-12-12

Status: not started; provisional until the recommendation is approved

Level: L (several repositories, each merge is a production deploy)

Effort estimate: not estimated; verify the Dockerfiles first.

## Dependencies

- After `IMP-047` in the queue, because both change the test setup in `pf-svc-common`; never in parallel on that repository.
- Same-repository order with `IMP-048` in the proxy: `IMP-048` first (it changes how the proxy image is built).

## Slices

- [ ] Verify how each service Dockerfile installs dependencies and which Python it uses.
- [ ] Decide the Python version and write the recommendation; run the product and technical gates.
- [ ] Align the shared test setup and each Dockerfile, one service at a time.
- [ ] Record one production merge per service with verification and rollback; update `AGENTS.md` and CI docs.
- [ ] Publish sanitized evidence and update the coordination Issue.
