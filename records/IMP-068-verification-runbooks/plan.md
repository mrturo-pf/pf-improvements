# Plan: verification runbooks

Date: 2026-12-23

Status: draft 2026-12-23; both intake gates passed 2026-12-23; brief approved 2026-12-23; registered 2026-12-23, Issue #155; not started

Level: M

Scope: Ordered steps for `brief.md`.

Related artifacts: `brief.md` (criteria 1 to 6).

## Dependencies

- Steps 1 and 2 touch no files and can run beside anything. Step 3 never runs in parallel with `IMP-066` if a role is edited.

## Steps

- [x] 0a. Product and technical gates run 2026-12-23, both approved with conditions, applied.
- [x] 0. Owner approval and registration, 2026-12-23; then the Issue, the manifest, the index and the roadmap entry follow `improvements/README.md` ("Registering a new improvement").
- [ ] 1. Investigation (read-only, `pf-agt-code-explorer`): list the required checks of each repository and, for each, whether it can skip silently, execute zero cases, or ignore a failed assertion. One line of evidence per check, no secrets.
- [ ] 2. Choose one or two candidates with the owner; record why the others were left out.
- [ ] 3. `pf-agt-coder` writes each runbook under `docs/agents/` in `pf-base` (five stages, at most 60 lines).
- [ ] 4. Follow each runbook once on the exact tree: planted failing fixture fails, clean fixture passes; record counts here.
- [ ] 5. Validate (criterion 6); `pf-agt-diff-reviewer`; the owner or `pf-agt-git` on the owner's command publishes.
- [ ] 6. Pilot note (criterion 5): would a skill have added anything? Record, then close or propose a new intake.

## Change log

- 2026-12-23: drafted from the `Decepticon` review at the owner's order; not registered.
- 2026-12-23: registered (Issue #155); brief approved by the owner; Project Queue rank 14 ordered by the owner, set by the owner in the Project (the `pf-agt-git` form for it is the subject of `IMP-065`, not yet implemented).
