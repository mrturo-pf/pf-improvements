# Recommendation: single rounding point and split reconciliation tolerances in the payroll computation

Date: 2026-12-30

Status: draft; written from the planner's design of 2026-12-30; gates returned APPROVED WITH CONDITIONS 2026-12-30 (conditions applied; verdicts not yet recorded in the lines below); owner approval pending

Level: L

Scope: `modules/pf-svc-income` code, tests and three documents; no schema, no route or response-shape change, no infrastructure.

Related artifacts: [brief](brief.md) (decisions D1 to D12 and criteria 1 to 15, closed and not reopened here) · [plan](plan.md)

Product-review: pending

Tech-review: pending

Approved: pending

Superseded-by: none

All file and line references are relative to `modules/pf-svc-income` at the commit read by the planner (HEAD of 2026-12-30, clean tree) and are to be re-read at implementation. `Q` below means `quantize_clp` with today's mode, which is the implicit decimal context default (half to even). Every figure in the examples is synthetic.

## 1. Executive recommendation

Ship ONE pull request in `pf-svc-income`, with commits in this order: tests first, then the single rounding with the mode unchanged, then the tolerances and the removal of the deduction-chain check, then the registry, `docs/api.md` and `AGENTS.md`. The mode step (criterion 15) is a later, separate pull request (limit date 2027-02-15). The change touches 6 source files for rounding, 5 for tolerances and 3 documents.

Rejected alternatives:

- Two pull requests (rounding, then tolerances): each merge deploys, the registry would be rebased twice against `IMP-044` FU2, and the rounding alone has almost no visible effect.

Adopted (owner, 2026-12-30), no longer a rejected alternative: computing the income tax in CLP, `Q(max(0, base_clp * marginal_rate - rebate_utm * utm_value_clp))`. The owner accepted it because it is mathematically the same number D2 defines (the unrounded `base_utm` still feeds only the bracket lookup) but it avoids the non-terminating division `base_clp / utm` before the single rounding: in the 28-digit decimal context an unrounded product can land about 1e-22 away from an exact .5 and flip the result at the mode step.

Queue rank 19 and roadmap row 10a still hold: scope, level and repositories are unchanged by this design.

## 2. Three facts from the code that correct inferences in the brief

None reopens a decision; they are recorded here and in the plan change log, and the brief is not amended.

- F1. `GET /payroll` and `GET /payroll/{id}` do NOT expose `net_pay_warning`: `PayrollPeriodRead` (`src/payroll/interfaces/api/routes/payroll.py:536-554`) has no warning field and `_build_payroll_period_read` (`:699-721`) does not set one. The warning is rebuilt on read in `build_payroll_summary_dto` (`src/payroll/infrastructure/db/repositories/payroll_repository_shared.py:641-667`) and in `payroll_repository_imports.py:577`, and surfaces only in import responses (`ImportedPeriodRead.net_pay_warning`, `routes/payroll.py:210, :253`) and in the 422 detail (through `ProcessImportedPayrollPeriods._refresh_imported_period`, `process_imported_payroll_periods.py:196`). So the 2 CLP value applies to every period at deploy, but the owner sees it only when a period is imported again.
- F2. No HTTP endpoint returns `cap_clp` or `capped_base_clp`: the read models at `routes/payroll.py:432-467` are never instantiated in `src` or tests, and the cap is not persisted. D7 and criterion 9 therefore apply to the domain value objects (`domain/contributions.py:90, :103, :117`) and the verification is a domain test, not a response test. `docs/api.md` and Postman do not change for criterion 9. The owner accepted on 2026-12-30 that criterion 9 is verified by a domain test, not a response test, with no `docs/api.md` or Postman change.
- F3. There is no compute endpoint: the brief's rollback sentence about re-running compute endpoints is not available. Recomputation happens only through re-import. Unemployment insurance and income tax are computed and stored only when the import does not declare them (`process_imported_payroll_periods.py:124-133`); pension and health amounts are always the declared ones and the computed values are used only for validation. Result read by the technical gate (2026-12-30; to be confirmed by a test of the owner's choice before release): a re-import with `period_id` deletes all items of the period (`payroll_repository_imports.py:537-542`) and recomputes unemployment and income tax when the file does not declare them (`process_imported_payroll_periods.py:123-133`; written by delete then insert, `payroll_repository_commands.py:138-160`); without `period_id` the import fails with a natural-key conflict (`payroll_repository_imports.py:245-294`). Limit: if the file declares unemployment or income tax, the declared value is stored and nothing is recomputed.

## 3. Every rounding and tolerance site (file:line; what; quantum or literal; today; after; criterion)

A. Single-rounding chain (changes now)

1. `domain/contribution_calculator.py:38`; cap in CLP; `quantize_clp`; cap rounded before use; after: `cap_exact = value_uf * uf_value_clp`, no rounding in the chain, and the `cap_clp` field is `Q(cap_exact)` for display (D7); criteria 1, 4, 9.
2. `contribution_calculator.py:39`; capped base; none; `min(taxable, rounded cap)`; after: `base_exact = min(taxable, cap_exact)`, the `capped_base_clp` field is `Q(base_exact)`; criteria 1, 9.
3. `contribution_calculator.py:51`; pension base amount; `quantize_clp` from the rounded base; after: `Q(base_exact * mandatory_rate)`; criterion 1.
4. `contribution_calculator.py:52`; pension additional; after: `Q(base_exact * additional_rate)`; criterion 1.
5. `contribution_calculator.py:99`; health base (7 percent); after: `Q(base_exact * mandatory_rate)`; this rounded amount stays the proration threshold (D2); criteria 1, 3.
6. `contribution_calculator.py:104-112` with `health_plan_proration.py:122-133`; health additional; `quantize_clp` once at the end; the UF to CLP conversion is already inside the proration (`:130`) with no intermediate rounding and the threshold is the rounded health base; the expression is unchanged and the value moves only because the base now comes from the exact cap; criterion 3 (pinned by a test).
7. `contribution_calculator.py:155, :157`; unemployment employee and employer; after: `Q(base_exact * rate)` (D4); criterion 4.
8. `contribution_calculator.py:160-165` `pension_base()`; capped base; returns `Q(base_exact)` to stay consistent with D7; callers are `tests/unit/domain/test_contribution_calculator.py:25` and a second one at `tests/unit/test_scaffold_modules.py:116` (value unchanged); criterion 9.
9. `domain/tax_calculator.py:22`; taxable base in CLP with `max(0, ...)`; unchanged (whole pesos from stored items, D2); criterion 2.
10. `tax_calculator.py:23-27`; base in UTM; `quantize_utm`; after: `base_clp = max(0, taxable - deductible)` and `base_utm = base_clp / utm` (unrounded), computed once by a helper; `base_utm` is used only for the bracket lookup and is sent to the port; criterion 2.
11. `tax_calculator.py:28-33`; tax in UTM with `max(0)`; `quantize_utm`; after: `tax_utm`, if kept, is informational and unrounded; it does not feed the tax; criterion 2.
12. `tax_calculator.py:34`; tax in CLP; after: `Q(max(0, base_clp * marginal_rate - rebate_utm * utm_value_clp))`, the single rounding; criterion 2.
13. `application/use_cases/compute_income_tax.py:48-58, :67-72`; base computed a second time, rounded, and sent to the bracket port; after: computed once by the helper and passed to the port (`:56-58`) and to the calculator, which never recomputes it; criterion 2.
13a. Consumers of the unrounded `base_utm` (M2): `src/payroll/infrastructure/http/income_tax_bracket_client.py:29, :38` sends `str(taxable_base_utm)` to `pf-svc-reference` as a query value and uses it in the cache key (the value grows from 6 decimals to up to 28 significant digits; the reference route accepts a plain `Decimal`, so no contract break), and the error message at `compute_income_tax.py:64`; criterion 2.
14. `application/services/complementary_insurance_cost_computation.py:89-103`; total across plans; sum of per-plan rounded values today; after: `Q(sum of exact per-plan costs)`; the UF date (`:74-79`) does not change (D8); criterion 6.

B. Tolerance sites (change now)

15. `shared/constants.py:6-20`; `RECONCILIATION_TOLERANCE_CLP` 150; removed and replaced by two constants (section 5); the comment is rewritten with no figures of any real period; criteria 5, 7, 10.
16. `application/services/contribution_computation.py:48-50` (used at `:99, :106, :113, :123`); four contribution concepts; after: report when the absolute difference is greater than 1 (a difference equal to the tolerance is accepted); criterion 5.
17. `application/services/complementary_insurance_validation.py:98-101`; complementary total; after: greater than 1 reports; criterion 5.
18. `application/dto.py:747`; default `tolerance_clp`; after: the concept constant; criterion 10.
19. `complementary_insurance_validation.py:217-226`; deduction-chain check with literal 1; removed; criterion 8.
20. `complementary_insurance_validation.py:228-237`; 15 percent ratio check; kept, and the method keeps its name `_validate_deduction_chain` (it keeps holding the ratio check; no rename, no test change at `test_complementary_insurance_validation.py:310-318`); criterion 8.
21. `payroll_repository_shared.py:128`; net-pay warning; after: a difference of at most 2 is accepted; the docstring at `:110-120` is rewritten; criteria 7, 10.
22. Stale text in `complementary_insurance_validation.py` (`:27`, `:41-42` "100 CLP", `:188-189`) rewritten; criterion 8.
23. `infrastructure/importers/xlsx_importer.py:261-275`; file-level net-pay equality (exact); its warning field is never forwarded; unchanged and outside the item.

C. Mode step only, unchanged now (criterion 15)

24. `src/income/domain/quantizers.py:18-35` (`quantize_clp`, `quantize_percent`, `quantize_currency_amount`).
25. `quantizers.py:13, :23-25` (`quantize_utm`, `_UTM_QUANT`) plus the re-export at `src/payroll/domain/quantizers.py:3-14`: REMOVED NOW because no caller is left after items 10, 11 and 13 (D5); its only test is `tests/unit/domain/test_tax_calculator.py:6, :28`. `__all__` in both quantizer files drops `quantize_utm`, and `AGENTS.md:45` and `financial-rules.md:519` mention it.
26. `src/income/domain/deflation.py:17`.
27. `domain/complementary_insurance.py:29` (the FIXED_CLP return line, no quantize call), `:36` (literal `Decimal("1")`), `:39-41` (literal `Decimal("0.01")`): stay as the per-plan display value and are no longer used for the total.
28. `routes/payroll.py:82-87` (`MoneyCLP` serializer `to_integral_value`; the comment at `:75` names half-even).
29. `routes/payroll.py:655-665` (`_to_money_int`).
30. `routes/payroll.py:583` (`quantize_percent`) and `:652` (`quantize_clp`).
31. `payroll_repository_shared.py:48` `_NET_INC_QUANT` (used at `:287, :288, :445`), `:443` (`quantize_percent`), `:606` (`quantize_currency_amount`).
32. `contribution_calculator.py:103` (`contracted_clp`, informational) and the new display roundings of `cap_clp` and `capped_base_clp`.
33. `complementary_insurance_validation.py:183, :196, :234` (warning-text formatting only).
34. `xlsx_importer.py:161, :189` (`to_integral_value` as an integrality comparison; mode-independent).

Outside the item (D1): `modules/pf-svc-reference/src/rates/domain/quantizers.py:11, :16` has a copy of the quantizers with no caller found in `src`; the bracket route takes an unrounded decimal (`.../income_tax_brackets.py:72-76`) and compares `lower <= base < upper` (`reference_data_repository.py:95-99`): no contract change. The SQL view `INC_MV_PAY_SUMMARY` belongs to `pf-db` and is not touched.

## 4. The single rounding, per chain

- Cap: `cap_exact = value_uf * uf_value_clp`; `base_exact = min(taxable_clp, cap_exact)`; `_capped_base` returns both; each builder sets `cap_clp = Q(cap_exact)` and `capped_base_clp = Q(base_exact)` on the result so the domain objects keep showing whole pesos (D7).
- Pension base `Q(base_exact * mandatory_rate)`; pension additional `Q(base_exact * additional_rate)`; health base `H = Q(base_exact * mandatory_rate)`.
- Health additional `Q(sum over sub-periods of max(0, active_uf * share * plan_uf - H * share))`: UF to CLP inside the sum, the threshold is the rounded `H`; the code is unchanged.
- Unemployment employee `Q(base_exact * employee_rate)`, employer `Q(base_exact * employer_rate)`.
- Complementary insurance: an unrounded domain function next to `calculate_complementary_insurance_cost` returns the exact cost (FIXED_CLP: the value; FIXED_UF: value times UF; VARIABLE_PERCENTAGE: salary times percentage divided by 100); the service sets `total_cost_clp = Q(sum of exact costs)`; each per-plan `cost_clp` keeps today's rounded value because it appears only in the plan breakdown text.
- Income tax: a domain helper (for example `ChileanTaxCalculator.taxable_base(taxable_income_clp, deductible_amount_clp, utm_value_clp)`) returns `base_clp = max(0, taxable - deductible)` and `base_utm = base_clp / utm` (0 when `utm <= 0`) with no quantize; the use case calls it once and passes `base_utm` to the bracket port. `base_utm` is used only for the bracket lookup. `income_tax` receives `base_clp` and `base_utm` from the helper and never recomputes the base from raw inputs (C8 checks that the port and the calculator see the same value). The tax is `Q(max(0, base_clp * marginal_rate - rebate_utm * utm_value_clp))`; `tax_utm`, if kept, is informational and unrounded. This is mathematically the same number D2 defines, but it avoids the non-terminating division before the single rounding (in the 28-digit context an unrounded product can land about 1e-22 away from an exact .5). The fields `taxable_base_utm` and `tax_utm` become unrounded; they are not persisted (only `tax_clp` is, `payroll_repository_commands.py:446-450`) and not exposed.
- `calculate_complementary_insurance_cost` must call the new exact function, so there is one copy of the FIXED_UF missing-rate check and the unknown-type error (jscpd strict threshold 0 on `src`). The total of a VARIABLE_PERCENTAGE plan changes quantum from cents to whole pesos (C14 pins it).

## 5. Tolerance constants

In `src/payroll/shared/constants.py`, replacing `RECONCILIATION_TOLERANCE_CLP`:

- `CONCEPT_RECONCILIATION_TOLERANCE_CLP = Decimal("1")`: pension base, pension additional, health base, health additional, complementary-insurance total.
- `NET_PAY_RECONCILIATION_TOLERANCE_CLP = Decimal("2")`: the net-pay warning.

Each has a one-line comment that states its use and the inclusive rule (D3): `abs(diff) > CONCEPT_...` reports a concept gap and `abs(diff) <= NET_PAY_...` accepts a net-pay gap. Uses: `contribution_computation.py:20, :50`; `complementary_insurance_validation.py:13, :98`; `dto.py:19, :747`; `payroll_repository_shared.py:39, :128`. The deduction-chain block at `complementary_insurance_validation.py:217-226` is removed; the ratio check at `:228-237` stays; the literal 15 stays inline (a threshold, not a tolerance or a quantum, and not one of the seven registry entries). The comment on the old constant carries figures of one real period; the new comments carry no figure and the pull request says the old text remains in git history (cleaning the history stays the owner's separate decision, D11).

## 6. Route-level behavior

- `period_has_reconciliation_conflict` (`application/services/import_reconciliation.py:13-39`) is not changed; three things become conflicts more often: (a) a contribution warning when the expected pension base is set (`:28-33`), now for any concept gap of 2 CLP or more; (b) any complementary-insurance warning without the pending prefix (`:34-38`), now a total gap of 2 CLP or more or the 15 percent ratio; (c) a net-pay warning with the expected net pay set (`:26-27`), now for a gap of 3 CLP or more. The deduction-chain warning can no longer cause a conflict.
- Both import routes raise `PayrollImportNotValidatedError` (422) and roll back in commit and validate mode (`routes/payroll.py:859-878` with `scope.resolve("validate")` at `:883`; `/import/json` around `:1060-1075`): unchanged code, only the thresholds move.
- `docs/api.md`: in the `/payroll/import/spreadsheet` row (line 124) and the `/payroll/import/json` row (line 126), add one sentence defining a genuine conflict: a declared pension base, pension additional, health base, health additional or complementary-insurance total that differs from the computed amount by more than 1 CLP, or a declared net pay that differs from the period summary net pay by more than 2 CLP; a difference equal to the tolerance is accepted. Nothing else changes; no Postman change (the Postman collection references the import routes, 7 matches, but holds no tolerance or warning text).

## 7. Tests (pf-agt-tester writes them first; synthetic figures only)

Layout: `tests/contract/` and `tests/acceptance/` (collected by `testpaths = ["tests"]`); no `__init__.py` under `tests/unit`, so every basename is unique and prefixed `test_imp072_`; shared builders go to `tests/helpers` (jscpd strict also runs on tests); `make test-cov` requires 100 percent coverage. The figures below were worked by hand and must be recomputed by the tester. F marks a case that fails before the change.

- C1 (criterion 1, 7 percent, F): cap 100 UF, UF 10,000.073 (exact cap 1,000,007.3), taxable 2,000,000: health base 70,001 (today 70,000).
- C2 (criterion 1, additional rate, F): cap 100 UF, UF 10,000.394 (exact cap 1,000,039.4), additional rate 0.0127: additional 12,701 (today 12,700); in the same case pension at 10 percent is 100,004 and health at 7 percent is 70,003, both as today.
- C3 (criterion 1, 10 percent tie pin, passes today): taxable 1,234,565 below the cap: pension 123,456 under half-even; labelled "updated by the mode step".
- C4 (criterion 9): in C1 and C2 `cap_clp` is 1,000,007 and 1,000,039 and `capped_base_clp` the same; below the cap `capped_base_clp` equals taxable. Domain tests (F2).
- C5 (criterion 3, F): one health plan for the full month, contracted 14 UF, plan UF 10,000.073, cap as in C1: additional 70,000 (today 70,001; the case also proves that the threshold is the rounded base); `contracted_clp` 140,001; plus a mid-month two-plan case that asserts one rounding of the total.
- C6 (criterion 4, F): unemployment cap 100 UF, UF 10,001.044 (exact cap 1,000,104.4), indefinite contract, taxable 2,000,000: employer 24,003 (today 24,002), employee 6,001.
- C7 (criterion 2, F): UTM 100,000, taxable 1,500,037, deductible 0, bracket 13.5 to 30 with rate 0.04 and rebate 0.54: tax 6,001 (today 6,002); kept.
- C8 (criterion 2, bracket boundary, F): use case with a recording stub port, UTM 2,500,000, base 33,749,999: the port receives exactly 13.4999996 (today 13.500000) and the calculator's `taxable_base_utm` is the same value.
- C9 (criterion 2): the existing fixture (830,000 at UTM 67,000) gives tax 0.
- C10 (criterion 6, F): two fixed-UF plans, UF 10,001.5, 0.3 UF and 0.2 UF: total 5,001 (today 5,000); per-plan display 3,000 and 2,000; a declared 5,002 gives no discrepancy warning. Tester note: the gross income must be above about 33,350 or the 15 percent ratio warning fires.
- C11 (criterion 5): for each of the four concepts, declared equal to expected plus 0, +1 and -1 gives no warning, +2 and -2 gives a warning that names the concept; the same for the complementary total.
- C12 (criterion 7): `build_net_pay_warning` with differences 2 and -2 gives none and 3 and -3 gives the message; "rebuilt on read": `build_payroll_summary_dto` with a stored `net_pay_difference_clp` of 3 returns the warning and with 2 returns none (tester note: the rebuilt-on-read case also needs `expected_net_pay_clp` set).
- C13 (criterion 8): a summary with gross minus discounts different from net returns no deduction-chain warning; a declared amount above 15 percent of gross still returns the ratio warning.
- C14 (criterion 6, M3, F): a VARIABLE_PERCENTAGE plan: the total is in whole pesos (today cents), pinned by a test.
- C15 (criterion 2, tie pin, passes today): a synthetic case where `base_clp * rate - rebate_utm * utm` is exactly a .5 value, pinned to today's half-even mode; labelled "updated by the mode step".
- C16 (criterion 2, M2): an adapter test (`income_tax_bracket_client.py`) that the value is never sent in exponent form (for example a zero base sends "0") and that the cache key uses the same string.
- A1 (criterion 5, F), `tests/acceptance/test_imp072_import_reconciliation_acceptance.py`: POST `/payroll/import/json` built like `tests/integration/api/test_payroll_import_json.py:72-149` but with a processing fake whose periods come from the REAL `build_imported_contribution_validation` and `build_net_pay_warning` (a canned warning would check the wrong thing): a 2 CLP concept gap gives 422 in commit and in validate mode and nothing is committed; a 1 CLP gap gives 200 (validated, and saved in commit mode); net pay 3 CLP gives 422 and 2 CLP gives 200.
- A2: the same two cases on `/import/spreadsheet` in validate mode.

Existing tests that change, each with its reason: `tests/unit/domain/test_tax_calculator.py:6, :28, :30, :54, :55` (`quantize_utm` removed; `taxable_base_utm` and `tax_utm` unrounded, so the `taxable_base_utm == 34.328358` assertion at `:54` breaks; the new parameter changes the call signature; tax values 0 and 67,420 do not change); `tests/unit/application/test_contribution_computation.py:202-253` (150 and 151 gaps become 1 and 2); `tests/unit/infrastructure/test_payroll_repository.py:721-749` (net-pay gaps 151 and 150 become 3 and 2; docstrings rewritten); `tests/unit/application/services/test_complementary_insurance_validation.py:183-199` (the 50 CLP "within tolerance" case becomes 1) and `:236-289` (the deduction-chain test is inverted to assert no such warning); `:310-318` does not change (no rename). `tests/unit/application/services/test_complementary_insurance_cost_computation.py:118` (`== 75000.00`) was checked and still passes. By reading, these do not change: `test_contribution_calculator.py`, `test_compute_income_tax.py`, `test_health_plan_proration.py`, `test_process_imported_payroll_periods.py`, `test_api_routes_payroll.py` (to be confirmed by running the suite).

`AGENTS.md` of `pf-svc-income` (edited by pf-agt-coder): under Validation add "Contract and acceptance tests" (`tests/contract/` for observable contracts: calculator and service boundaries and the import route 422 and 200; `tests/acceptance/` for brief criteria, one file per improvement named `test_<imp-id>_*.py`; the tester writes them first and the coder may not edit them, with a link to the root `AGENTS.md` section; synthetic figures only, unique basenames, 100 percent coverage applies) and remove `quantize_utm()` from the Financial precision line (`AGENTS.md:45-46`).

Verification commands: `make test`, or `.venv/bin/pytest tests/contract tests/acceptance -q`, and `make check` for criterion 13; for criterion 10, `rg -n "RECONCILIATION_TOLERANCE_CLP|Decimal\(\"150\"\)|100 CLP" src` returns nothing, plus a review of the docstrings.

## 8. Registry edits (the seven entries of D9, widened by owner decision of 2026-12-30; rebased after any FU2 fill-in)

In addition to the seven entries, the pull request makes factual edits ("Implemented in" and "Notes" only) to three more entries: Cap converted to CLP (`financial-rules.md:111`, `cap_clp` is now display only), Complementary-insurance cost (`:312`, the total is rounded once) and Income tax brackets (`:338`, the base is computed once). The entry at `:471` stays unchanged. This widens D9 by owner decision of 2026-12-30.

- CLP quantum (`docs/financial-rules.md:480-500`): rewrite "Rounding point" as implemented (each chain of section 4, the exact cap, `cap_clp` and `capped_base_clp` shown rounded); add the three code files to "Implemented in"; remove the "code rounds at each step" sentences; mark the unemployment OPEN item and the two ambiguity OPEN items as closed by D4 and D2; the expected mode (half up, to be checked), the mode used by the code today (half to even) and the December 2026 pending case stay because the mode step is open.
- UTM quantum (`:502-522`): "Retired by IMP-072 (D5): the code no longer rounds UTM amounts"; keep the heading for history.
- Percent quantum (`:524-544`) and Currency quantum (`:546-566`): only a note that the rounding mode is set at the mode step; the rounding point stays with the owner.
- Reconciliation tolerance (`:568-588`): value 1 CLP, implemented, inclusive, with the constant and its uses; close the superseded 150 sentences and the equality OPEN (D3); keep the case of the blocked re-import described without any figure of the gap (the registry entry and plan step 10 are its only record, since the in-code pointer disappears with the old comment). `tests/unit/infrastructure/test_payroll_repository.py:497-525` may hold real figures and is outside this item (the owner decides).
- Net-pay tolerance (`:590-610`): value 2 CLP, implemented, inclusive, with the constant; implemented in `payroll_repository_shared.py` only, with the deduction-chain check removed.
- Deflation (`:682-702`): a note that its mode is set at the mode step.
- Stays "to be confirmed by the owner" or "to be filled": rounding modes, validity, sources, Last verified, production evidence and the Unit of the net-pay entry.

## 9. Ordered steps, slicing, rollback, cost

All steps are in `pf-svc-income`, on one branch and one pull request.

1. `pf-agt-tester`: writes C1 to C16, A1 and A2, updates the existing tests listed above and records which fail before the change (expected: C1, C2, C5, C6, C7, C8, C10, C11 at 2 CLP, C14, C12 at 3 CLP, the C13 deduction case and A1 at 2 CLP).
2. `pf-agt-coder`, single rounding with the mode unchanged: `contribution_calculator.py`, `tax_calculator.py`, `compute_income_tax.py`, `complementary_insurance.py`, `complementary_insurance_cost_computation.py`, `income/domain/quantizers.py`, `payroll/domain/quantizers.py`.
3. `pf-agt-coder`, tolerances: `constants.py`, `contribution_computation.py`, `complementary_insurance_validation.py`, `dto.py`, `payroll_repository_shared.py`.
4. `pf-agt-coder`, documents: `financial-rules.md` (seven entries plus factual edits to three more), `docs/api.md` (two sentences), `AGENTS.md`.
5. `make check`, then `pf-agt-diff-reviewer`, `pf-agt-finance-reviewer` and `pf-agt-sec-reviewer` in parallel, given the table of section 3 and the list of changed tests; the finance reviewer is told that the pull request also edits three more registry entries (Cap converted to CLP, Complementary-insurance cost, Income tax brackets; factual edits only), which widens D9 by owner decision of 2026-12-30.
6. The pull request through `pf-agt-git` on the owner's command; the commit is marked as a breaking change (owner decision 2026-12-30): the subject has `!` after the type and a `BREAKING CHANGE` footer saying that imports with a gap of 2 to 150 CLP (3 to 150 for net pay) now fail with 422; the body states criterion 12: any import, including a re-import of an old period, with a gap of 2 to 150 CLP (3 to 150 CLP for net pay) fails with 422, the February 2025 case cannot be re-imported until its reference data is fixed, and the net-pay value applies at deploy to every period but is visible only on import (F1); no at sign in the body. The body also states: (a) the bypass of the 422 is a change of a named tolerance constant, which needs a merge and a deploy; (b) a local validate-mode pass of the owner's own files before the merge is advisable and is not a gate (D10), recording only counts; (c) the per-plan amounts in the complementary warning text may not add up to the total, by at most 1 CLP per plan; (d) the February 2025 case stays blocked until its reference data is fixed; (e) rollback means a revert plus a re-import (no compute endpoint).
7. Criterion 14: the owner's net-pay conflict check 7 days after the merge.
8. The mode step as a separate pull request, limit date 2027-02-15 (criterion 15); C3 and C15 are the tie tests it updates. The income tax is already computed as `base_clp * rate - rebate_utm * utm` (M1), so no non-terminating division sits before the rounding; the 28-digit note (an unrounded product about 1e-22 away from an exact .5) applies to any remaining unrounded product.

Slicing: one pull request, because the tests and the code must be green together for the 100 percent coverage gate, the registry is rebased once and there is one deploy.

Rollback: revert the pull request (it redeploys); there is no schema; imports that failed persisted nothing; unemployment and income tax rows computed by the new code (only for imports that did not declare them) may differ by a few pesos and are restored only by re-import (F3; the technical gate read that a re-import with `period_id` replaces them, with the limit that declared values are stored as declared; to be confirmed by a test of the owner's choice before release).

Cost (inferred, not measured): no new infrastructure; one scale-to-zero deploy on merge; about one tester run, two to three coder runs and three parallel reviews, roughly one working day of agent time and owner review of roughly 1 to 2 hours (inferred, not measured; the review surface is the table of section 3 and the list of changed tests). The cheaper option of changing only the tolerances was rejected: D1 and D8 require the rounding change.

## 10. Risks, open questions and defaults

- Q1 (default applied): the old comment on the constant is rewritten without any real figure; the old text remains in git history and cleaning that history is the owner's separate decision (D11).
- Q2 (default applied): F1 to F3 are recorded as corrections in the plan change log, with no brief amendment, since no decision changes.
- Q3 (default applied): the per-plan amounts in the complementary warning text keep today's rounding and may not add up to the total (at most 1 CLP per plan); accepted and revisited at the mode step.
- With D12 the owner's next monthly import fails with 422 for any gap of 2 CLP or more (3 or more for net pay); accepted by the owner.
- `pf-svc-reference` keeps its quantizer copy (D1 follow-up); it has no caller.
- Not verified by the planner: whether the tests listed as unchanged stay green (needs a test run); `pf-postman` and `pf-sheets` (the brief's search taken as given); release automation and the SemVer impact; whether the coder's brief may name `AGENTS.md` (the orchestrator decides). The hand-worked synthetic figures were not run.
