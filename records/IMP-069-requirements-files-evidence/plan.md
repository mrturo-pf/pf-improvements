# Plan: check `requirements*` files in the lockfile evidence script

Date: 2026-12-23

Status: draft; intake gates pending; not started

Level: M

Scope: Ordered steps for `brief.md`.

Related artifacts: `brief.md` (criteria 1 to 5).

## Dependencies

- Depends on `IMP-064` merged (done).
- Never in parallel with another change to `scripts/quality/`.

## Steps

- [ ] 1. Tests first (`pf-agt-tester`, `scripts/quality/tests/`): one test per pinned/unpinned case of criteria 1 and 2 (extras, markers, continuation lines, `==1.*`, ranges, URL and VCS with a planted credential), option lines ignored (criterion 3), symlink, symlinked directory, oversized and malformed cases (criterion 4), the `limits` text assertion (criterion 5).
- [ ] 2. `pf-agt-coder` adds the `unpinned-requirement` rule to `scripts/quality/check-lockfiles.py` and updates `scripts/quality/README.md`; the 47 existing tests pass unchanged.
- [ ] 3. `pf-agt-sec-reviewer` and `pf-agt-diff-reviewer` on the diff; `check_docs.py --strict`.
- [ ] 4. Run both scripts over `pf-base` and the module checkouts (counts only); no module uses `requirements*`, so the expected count is zero; record it.
- [ ] 5. [OP] The owner commits and publishes the pull request; merge; acceptance gates; release.

## Rollback

Revert the pull request.

## Change log

- 2026-12-23: product gate APPROVED WITH CONDITIONS (register deferred, rank 42, trigger gate) and technical gate APPROVED WITH CONDITIONS (Level M; drop `-r` following, define pinned, URL and VCS handling, malformed, docs); conditions applied to the brief.
- 2026-12-23: drafted at the owner's request (conversation: "Registremolos ahora"). Intake gates pending.
