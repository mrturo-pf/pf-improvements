# Plan: GCP auth without a silent fallback

Date: 2026-12-18

Level: L. Brief: [`brief.md`](brief.md).

## Steps

- [x] Owner, read-only: list `GCP_SA_KEY` at organization level (done 2026-12-18, see the change log); read the last-authentication date of the two user-managed keys (Policy Analyzer enabled on 2026-12-18; the data appears after a delay); confirm the last deploy of each consumer used Workload Identity.
- [x] Disable the keys now, ahead of the queue (reversible): done 2026-12-18 by the owner's order, see the change log. The last-use date is still to be read (Policy Analyzer shows it after a delay).
- [ ] Contract test first in `pf-svc-common` `tests/contract/`: the `gcp-auth` action has no key path.
- [ ] `pf-svc-common`: remove the JSON-key step and its `continue-on-error`, the `credentials_json` input, and the `GCP_SA_KEY` secret declaration in `deploy-reusable.yml` (deploy and smoke-test jobs).
- [ ] Consumers, one at a time (`pf-ops-billing`, `pf-svc-user`, `pf-svc-reference`, then `pf-svc-income`): bump the pin; record a Ready revision and a smoke pass; update docs and workflow comments.
- [ ] Owner: delete the keys and secrets after the rollback window; record the after-inventory.
- [ ] Correct the `IMP-005` record and update the coordination Issue.

## Dependencies

- `IMP-025` first slice (checkout pin).

## Change log

- 2026-12-18: registered after the intake review. Queue rank 13, right after `IMP-023` (owner decision).
- 2026-12-18 (owner order, run read-only and then one change): the organization secrets hold no `GCP_SA_KEY` (names only: `GCP_PROJECT_ID`, the `MAIL_*` set and `PF_SHEETS_API_KEY`), so with the earlier repository and environment checks no `GCP_SA_KEY` secret exists anywhere that was listed and the fallback has no key to use today. The two user-managed keys of the legacy deployer service account were disabled (not deleted); re-enabling is possible if something legacy breaks. Deletion waits for the rollback window.
