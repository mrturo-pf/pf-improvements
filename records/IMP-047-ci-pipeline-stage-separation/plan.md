# Plan: CI pipeline stage separation

Date: 2026-12-12

Status: not started; provisional until the recommendation is approved

Level: L

Effort estimate: 3 to 4.5 days (reliability medium-low). Rank and order: see `portfolio-roadmap.md` and the Project.

## Dependencies

- Hard: `IMP-025` first slice (same files: `deploy-reusable.yml` and the pin lines in the services; it also pins the `pf-svc-common` checkout to the caller's SHA).
- Hard: `IMP-044` and `IMP-032` before the `pf-db` slice (same repository and workflow). The `pf-db` queue is `IMP-044`, `IMP-032`, `IMP-049`, `IMP-047`, `IMP-034`.
- Hard: `IMP-043` and `IMP-025` are not run in parallel on `pf-svc-common`.
- Hard: `IMP-049` before the `pf-db` slice (queue order above) and `IMP-037` before the `pf-postman` slice (never in parallel on that repository, after `IMP-032`); both ranked ahead of `IMP-047` from 2026-12-22, behind it from 2026-12-23, and ahead of it again since 2027-01-01 (`IMP-049` rank 22, `IMP-037` rank 23, `IMP-047` rank 26).
- Feeds `IMP-024`: rule D disappears with build once.

## Slices

- [ ] Refresh the investigation matrix for all ten repositories (workflow, job, step, trigger, class A/B/C/D or repeated or dead guard, mapped required PR check, `path:line`) after `IMP-025`, `IMP-036`, and `IMP-044`; list the required checks per repository before the change.
- [ ] Collect the recent runs of the secret pre-flight for the three services and decide: blocking or removed (leave it to `IMP-037` if that removes it as an `X-API-Key` leftover).
- [ ] `pf-svc-common`: install from `uv.lock` in frozen mode; add `actionlint` as a PR check without making it required; confirm a stable name on a second PR; make it required and update `AGENTS.md`; remove `test` on push; document the rule that no consumer raises the SHA without a green bump PR.
- [ ] Services, one at a time (`pf-svc-reference`, then `pf-svc-income`, then `pf-svc-user`): bump the pin; link a PR run where the required jobs executed; link the first post-merge deploy; record the revert-the-pin rollback.
- [ ] `pf-db`: remove `check` on push after `IMP-044`, `IMP-032` and `IMP-049` (hard prerequisite); keep the `IMP-044` downgrade and real-seed checks in the required PR `check`; rewire `migrate`, which today `needs: check` (a skipped needed job skips `migrate`); keep `migrate` and its verification; record the residual pin risk.
- [ ] `pf-sheets`, `pf-postman` (after `IMP-037`, hard prerequisite), `pf-improvements`: remove the push-time re-runs (the triple `jq` in `pf-postman`, the re-validation in `pf-improvements`).
- [ ] Record merge-to-production time before and after; update each changed repository's `AGENTS.md` and CI docs; publish sanitized evidence and update the coordination Issue.

## Change log

- 2026-12-28: the `pf-db` slice keeps the `IMP-044` downgrade and real-seed checks in the required PR `check` and rewires `migrate` (owner decision of 2026-12-28 put the downgrade check in `IMP-044`).
- 2026-12-18: the step "`pf-svc-common`: install from `uv.lock` in frozen mode" needs committed lockfiles, which no consumer has; it moves to `IMP-050` (first slice) and is dropped from this plan.
