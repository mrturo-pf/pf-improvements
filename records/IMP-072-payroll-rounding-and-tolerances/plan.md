# Plan: single rounding point and split reconciliation tolerances in the payroll computation

Date: 2026-12-30

Status: registered 2026-12-30, Issue 188; intake review done 2026-12-30; brief approval and gate verdicts recorded 2026-12-30; Queue rank 19 set in the Project 2026-12-30 (ranks 19 to 44 shifted by one); not started

Level: L

Scope: Ordered steps for `brief.md`.

Related artifacts: `brief.md` (criteria 1 to 15 and decisions D1 to D12) · `recommendation.md` (draft 2026-12-30).

## Dependencies

- Edits to `modules/pf-svc-income/docs/financial-rules.md` are serialized with `IMP-044` FU2 (D9): the implementation pull request edits only the seven named entries of `financial-rules.md` in `pf-svc-income` (CLP quantum, UTM quantum, Percent quantum, Currency quantum, Reconciliation tolerance, Net-pay tolerance, Deflation) and, by owner decision of 2026-12-30, makes factual edits ("Implemented in" and "Notes" only) to three more (Cap converted to CLP, Complementary-insurance cost, Income tax brackets); it is rebased after any FU2 fill-in.
- Step 9 (the mode step) starts only when the owner has the December 2026 pension figure; limit date 2027-02-15 (criterion 15); it may stay open after the release.
- The recommendation (step 1) and both gates come before any test or code.

## Steps

- [x] 0a. Intake review 2026-12-30: product round 1 and round 2, technical round 1, all approved with conditions, applied to the brief.
- [x] 0. Owner approval recorded by `pf-agt-recorder`, Issue created, Project item and Queue rank 19 set, manifest, index and roadmap entry (`improvements/README.md`, "Registering a new improvement"). Done 2026-12-30: owner approval and gate verdicts recorded, Issue 188, Project item and Queue rank 19, manifest, index, roadmap.
- [x] 1. `pf-agt-planner` writes the recommendation (design: the single-rounding sites, a table of every rounding site before and after, the constants for the tolerances, the route-level behaviour of the 422). Recommendation written 2026-12-30 (both gates returned APPROVED WITH CONDITIONS 2026-12-30 and the conditions are applied; the verdicts are not recorded yet and the owner approval is pending).
- [ ] 2. Product gate and technical gate on the recommendation; the owner approves.
- [ ] 3. `pf-agt-tester` creates `tests/contract/` and `tests/acceptance/` in `modules/pf-svc-income` (documented in its `AGENTS.md`) with synthetic tests first: criteria 1 to 9, including the route-level 422 and 200 tests.
- [ ] 4. `pf-agt-coder` implements the single rounding with the rounding mode unchanged (criteria 1 to 4, 6, 9).
- [ ] 5. Tolerances and the removal of the deduction-chain check, keeping the 15 percent ratio check (criteria 5, 7, 8, 10).
- [ ] 6. Registry edits (criterion 11) and the rewrite of the stale comments and docstrings.
- [ ] 7. `make check` of `pf-svc-income`; `pf-agt-diff-reviewer`, `pf-agt-finance-reviewer` and `pf-agt-sec-reviewer` in parallel on the diff.
- [x] 7a. Before release: verify whether a re-import replaces stored computed UNEMPLOYMENT_INSURANCE and INCOME_TAX rows, and amend the rollback sentence of the plan with the result (F3). Verified by reading at the technical gate 2026-12-30; to be confirmed by a test of the owner's choice before release.
- [ ] 8. The owner publishes the pull request; 7 days after the merge the owner checks the net-pay conflicts and records only the count (criterion 14).
- [ ] 9. Mode step (criterion 15), gated on the owner's evidence.
- [ ] 10. Follow-ups outside this item: the February 2025 health plan `valid_from` reference data fix (owner responsible); cleaning the real figures already present in `HIST-010` and two places of `pf-svc-income` (owner decision, outside this item); the quantizer copy in `pf-svc-reference`.

## Change log

- 2026-12-30: drafted from the owner decisions recorded in the financial rules registry (`IMP-044` FU2 work).
- 2026-12-30: intake review done (three runs); conditions applied to the brief.
- 2026-12-30: owner answers applied to the brief as D1 to D12 (import blocking: option (a)), Queue rank 19 ordered (not yet set in the Project), dates for criteria 14 and 15; brief approval pending recorder.
- 2026-12-30: the recorder lines (brief approval and both gate verdicts) were recorded; Queue rank 19 was set in the Project (ranks 19 to 44 shifted by one); step 0 done.
- 2026-12-30: recommendation drafted by pf-agt-planner (Level L design), written to recommendation.md; gates and owner approval pending; three code facts F1 to F3 recorded in recommendation section 2 (no brief amendment).
- 2026-12-30: criterion 9 changed from a response test to a domain test (owner accepted 2026-12-30), because no endpoint returns the cap (F2).
- 2026-12-30: F1 to F3 recorded as corrections to two statements of the approved brief (the rollback sentence about compute endpoints, and net_pay_warning reaching GET /payroll), without amending the brief; owner informed at the product gate 2026-12-30.
- 2026-12-30: technical gate on the recommendation: APPROVED WITH CONDITIONS; conditions applied to recommendation.md; owner decisions of 2026-12-30: D9 widened to three more registry entries (factual edits), exact income tax form adopted, commit marked as breaking change. Test cases C14 to C16 added (C14 variable-percentage total in whole pesos, C15 income tax tie pin, C16 bracket client value format and cache key).
- 2026-12-30: F3 result: verified by reading at the technical gate 2026-12-30 (a re-import with period_id deletes the period items and recomputes unemployment and income tax when the file does not declare them; declared values are stored as declared); to be confirmed by a test of the owner's choice before release (step 7a).
