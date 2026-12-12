# Plan: backend user-context trust model

Date: 2026-12-11

Status: not started; provisional until the recommendation is approved

Level: L

## Slices

- [ ] Investigate the current invokers and effective permissions of each backend, including project-level roles (read-only).
- [ ] Write the recommendation with options, cost impact, and rollout and rollback.
- [ ] Implement in dependency order (proxy, then backends) with a contract test at the integration boundary.
- [ ] Validate, publish sanitized evidence, and update the coordination Issue.
