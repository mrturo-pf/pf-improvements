# Plan: adopt the practices of the `security-audit` skill

Date: 2026-12-22

Status: brief approved 2026-12-22 by the owner; slice 1 merged 2026-12-23 (pf-base PR 156); slice 2 merged 2026-12-23 in both services (proxy PR 54, pf-svc-user PR 35); the redeploy decision is resolved (see change log); the pf-svc-user proxy-identity gap (K1) awaits the owner's decision on a separate IMP

Level: L

Scope: Ordered steps for the three slices of `brief.md`. Steps labeled [OP] are run by the owner (or by the main session on the owner's explicit order); `pf-agt-git` cannot stage `.agents/`.

Related artifacts: `brief.md` (criteria 1 to 6); `.agents/roles/pf-agt-sec-reviewer.md`; `.agents/shared/`; the `AGENTS.md` of `pf-svc-gateway-proxy` and `pf-svc-user`.

## Dependencies

- Blocked by: none (`IMP-062` is released).
- Never in parallel with `IMP-059`; run one after the other on `pf-base` branches.
- Slice 2 does not start before slice 1 merges.

## Slice 0: records

- [x] (2026-12-22) Register `IMP-063`: brief, plan, `improvements.json`, `index.md`, `portfolio-roadmap.md`, generated files.
- [x] (2026-12-22) [OP] The owner approved the brief. (2026-12-23) The owner chose a PF-written checklist over verbatim vendoring. The decision on accepting the redeploy of a docs-only merge in each service moves to slice 2 and is still open.

## Slice 1: role and shared files (`pf-base`)

- [x] (2026-12-23) Record the current tool list of `pf-agt-sec-reviewer` (before).
- [x] (2026-12-23) Read the upstream commit SHA from the git log of the upstream checkout; record it here and in the checklist attribution.
- [x] (2026-12-23) Record the `cyber-neo` upstream SHA: `499b62e6912ac6a01c6c9a311350464de1eff7ed` (read 2026-12-22 from `.git/refs/heads/main` of the checkout, because the guarded shell refused `git -C` outside the workspace; confirm with `git log -1` run in the local `cyber-neo` checkout). Note its authorship inconsistency: `plugin.json` author "mhenry" versus commit authors Enrique Henry and soyenriquerocha.
- [x] (2026-12-23) Do not copy files carrying watermarks (zero-width characters in the README, `id: er-d5e6e8b1` markers).
- [x] (2026-12-23) Validate the `cyber-neo` grep seeds against the modules to rule out false positives before adding them.
- [x] (2026-12-23) Write the attack-class checklist under `.agents/shared/` (eight classes, PF terms, short), with attribution, the MIT notice and the SHA; no mixing of verbatim and adapted text; remove or rewrite links to files not copied.
- [x] (2026-12-23) Update `pf-agt-sec-reviewer.md`: severity = likelihood x impact; hardening notes; verdict mapping onto CLEAR / FINDINGS / NEEDS INFORMATION and the four severities; "facts for owners"; two-pass method; threat-model step (base of the change, evidence only, never drops Critical or High with high confidence); an optional `CWE/OWASP` field on Critical and High findings; the test-first remediation rule (`pf-agt-tester` writes the test in `tests/contract/`, then `pf-agt-coder` fixes); name every new shared file explicitly. The rule is stated in the sec-reviewer role only: the `pf-agt-orchestrator` and `pf-agt-tester` roles stay unchanged.
- [x] (2026-12-23) Run `scripts/sync-agents.py` and a second clean run; confirm the tool list is unchanged (after).
- [x] (2026-12-23) `Documentation links` check passes in `pf-base`.
- [x] (2026-12-23) `pf-agt-sec-reviewer` reviews the diff (trigger group "Agent and tooling config"); `pf-agt-diff-reviewer` on the diff.
- [x] (2026-12-23) Dry run of the updated reviewer on one real past diff; record the verdict in the new format in the change log.
- [x] (2026-12-23) [OP] The owner committed and published the `pf-base` pull request (PR 156); merged.

## Slice 2: threat models (after slice 1 merges)

- [x] (2026-12-23) `pf-svc-gateway-proxy`: `THREAT-MODEL.md` (no URLs, project ids, service-account emails or Cloud Run hosts; every `paths:` glob matches an existing file); name it in `AGENTS.md`.
- [x] (2026-12-23) `pf-svc-user`: the same, in parallel with the proxy.
- [x] (2026-12-23) [OP] The owner approves each text before merge; each is merged by pull request in its repository.
- [x] (2026-12-23) [OP] Resolved: the owner merged both. pf-svc-user did not redeploy (the shared workflow skips test and deploy for a push of only `*.md` files); the proxy `deploy.yml` has no filter, so its merge very likely redeployed (jobs not checked). Original wording: the owner decides whether and when to accept the redeploy of each docs-only merge (deferred from slice 0 on 2026-12-23; ask before touching a service) (the deploy workflows have no path filter).

## Follow-ups

- The paid owner-run audit (about 34 USD, 2-4 h, key and spend source undecided) gets its own intake; each finding becomes its own IMP.

## Rollback

Revert the `pf-base` pull request; delete each `THREAT-MODEL.md` by pull request. No data, schema or contract changes.

## Change log

- 2026-12-22: registered after the product and tech review lines (both approved with conditions, applied in the brief). Issue 150. Queue position `3g3`, before `IMP-059`. The brief awaits the owner's approval.
- 2026-12-22: amendment approved by the owner (conversation): `cyber-neo` as a second bounded upstream source (grep seeds, CWE/OWASP tag, test-first remediation of Critical and High findings). Slice 1 steps added.
- 2026-12-23: slice 1 written in the `pf-base` working tree, not committed (the owner commits `.agents/`). Files: `.agents/roles/pf-agt-sec-reviewer.md` (modified), `.agents/shared/security-attack-classes.md` and `.agents/shared/security-attack-classes.LICENSE` (new). Tool list before and after: `Read, Glob, Grep, Bash` (unchanged). Upstream SHAs: `security-audit` `ff8913ca900023b4b50b7d0db54fb9c321d7d29f` (2026-12-17), `cyber-neo` `499b62e6912ac6a01c6c9a311350464de1eff7ed` (2026-12-09, confirmed with `git log -1`). The owner chose PF-written text over verbatim vendoring. The redeploy decision stays open for slice 2. `sync-agents.py` ran twice clean, `check_docs` 0 findings, 60 hook drift tests pass.
- 2026-12-23: reviews. `pf-agt-sec-reviewer` CLEAR. `pf-agt-diff-reviewer` CHANGES NEEDED on the first pass (Medium: missing MIT notice and an unsupported "Portions Copyright" claim; Low: verdict names, scope clause, base undefined), fixed, then READY on the second pass (Low: `git show` not in the role's command list, base undefined), fixed.
- 2026-12-23: dry run (criterion 5). The updated reviewer ran on the merged IMP-062 commit `23930b1` (pf-agt-git Project Status). Verdict: `CLEAR`, no Critical, High, Medium or Low findings. The new output format worked without gaps (Hardening notes, Facts for owners, Triggers matched, Inferred, Not verified). Hardening notes: the hook admits any `mrturo-pf/<repo>` issue URL, not only repos of Project 1; a `/issues/N` URL that is a pull request is accepted (accepted by the owner 2026-12-22); the stored token has `project` scope. Limits: the run did not read the guard test file, `settings.json`, or `verification-discipline.md`, and pf-base has no `THREAT-MODEL.md`, so the threat-model step was not exercised; the CLEAR rests on the guard code alone. The first pass of the diff-reviewer was run before the scope clause and base definition were added.
- 2026-12-23: slice 2 delivered. `pf-svc-gateway-proxy/THREAT-MODEL.md` (3 surfaces, 13 invariants, G1 and G2; PR 54, merge `71b4a2c`) and `pf-svc-user/THREAT-MODEL.md` (4 surfaces, 14 invariants, known gap K1; PR 35, merge `b4d68a1`), each named in the repository `AGENTS.md`. `check_docs` 0 findings in both. The pf-svc-user push was first blocked by the pre-push `duplicate-code` check (7 jscpd clones already failing on `main` locally; the unpinned `npx jscpd` is the likely cause). The owner chose a separate refactor, PR 34 (merge `df9cf4e`): a `_domain_errors` context manager in `api.py` and three test helpers, 0 clones, CI green including the database integration tests that could not run locally. Redeploy: pf-svc-user did not redeploy (docs-only skip, only `Detect release changes` ran); the proxy merge's jobs were not inspected. K1: `pf-svc-user` trusts `X-PF-User-ID` and does not verify in code that the caller is the proxy runtime identity (protection is Cloud Run IAM only), which the root `AGENTS.md` requires of a `pf-svc-*` backend; no tracking issue was found; a separate IMP is recommended and awaits the owner. Not verified: absence of copied upstream text; concurrency invariants I6, I7, I11 and I12 were read in code, not exercised; IAM bindings are owner-verified.
