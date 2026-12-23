# Plan: adopt the practices of the `security-audit` skill

Date: 2026-12-22

Status: brief approved 2026-12-22 by the owner; no step has started; two owner decisions still open (see the brief)

Level: L

Scope: Ordered steps for the three slices of `brief.md`. Steps labeled [OP] are run by the owner (or by the main session on the owner's explicit order); `pf-agt-git` cannot stage `.agents/`.

Related artifacts: `brief.md` (criteria 1 to 6); `.agents/roles/pf-agt-sec-reviewer.md`; `.agents/shared/`; the `AGENTS.md` of `pf-svc-gateway-proxy` and `pf-svc-user`.

## Dependencies

- Blocked by: none (`IMP-062` is released).
- Never in parallel with `IMP-059`; run one after the other on `pf-base` branches.
- Slice 2 does not start before slice 1 merges.

## Slice 0: records

- [x] (2026-12-22) Register `IMP-063`: brief, plan, `improvements.json`, `index.md`, `portfolio-roadmap.md`, generated files.
- [ ] [OP] The owner approves the brief and decides: PF-written checklist or verbatim vendoring; accepting the redeploy of a docs-only merge in each service.

## Slice 1: role and shared files (`pf-base`)

- [ ] Record the current tool list of `pf-agt-sec-reviewer` (before).
- [ ] Read the upstream commit SHA from the git log of the upstream checkout; record it here and in the checklist attribution.
- [ ] Record the `cyber-neo` upstream SHA: `499b62e6912ac6a01c6c9a311350464de1eff7ed` (read 2026-12-22 from `.git/refs/heads/main` of the checkout, because the guarded shell refused `git -C` outside the workspace; confirm with `git log -1` run in the local `cyber-neo` checkout). Note its authorship inconsistency: `plugin.json` author "mhenry" versus commit authors Enrique Henry and soyenriquerocha.
- [ ] Do not copy files carrying watermarks (zero-width characters in the README, `id: er-d5e6e8b1` markers).
- [ ] Validate the `cyber-neo` grep seeds against the modules to rule out false positives before adding them.
- [ ] Write the attack-class checklist under `.agents/shared/` (eight classes, PF terms, short), with attribution, the MIT notice and the SHA; no mixing of verbatim and adapted text; remove or rewrite links to files not copied.
- [ ] Update `pf-agt-sec-reviewer.md`: severity = likelihood x impact; hardening notes; verdict mapping onto CLEAR / FINDINGS / NEEDS INFORMATION and the four severities; "facts for owners"; two-pass method; threat-model step (base of the change, evidence only, never drops Critical or High with high confidence); an optional `CWE/OWASP` field on Critical and High findings; the test-first remediation rule (`pf-agt-tester` writes the test in `tests/contract/`, then `pf-agt-coder` fixes); name every new shared file explicitly. The rule is stated in the sec-reviewer role only: the `pf-agt-orchestrator` and `pf-agt-tester` roles stay unchanged.
- [ ] Run `scripts/sync-agents.py` and a second clean run; confirm the tool list is unchanged (after).
- [ ] `Documentation links` check passes in `pf-base`.
- [ ] `pf-agt-sec-reviewer` reviews the diff (trigger group "Agent and tooling config"); `pf-agt-diff-reviewer` on the diff.
- [ ] Dry run of the updated reviewer on one real past diff; record the verdict in the new format in the change log.
- [ ] [OP] The owner commits and publishes the `pf-base` pull request; merge.

## Slice 2: threat models (after slice 1 merges)

- [ ] `pf-svc-gateway-proxy`: `THREAT-MODEL.md` (no URLs, project ids, service-account emails or Cloud Run hosts; every `paths:` glob matches an existing file); name it in `AGENTS.md`.
- [ ] `pf-svc-user`: the same, in parallel with the proxy.
- [ ] [OP] The owner approves each text before merge; each is merged by pull request in its repository.
- [ ] [OP] The owner decides when to accept the redeploy of each docs-only merge (the deploy workflows have no path filter).

## Follow-ups

- The paid owner-run audit (about 34 USD, 2-4 h, key and spend source undecided) gets its own intake; each finding becomes its own IMP.

## Rollback

Revert the `pf-base` pull request; delete each `THREAT-MODEL.md` by pull request. No data, schema or contract changes.

## Change log

- 2026-12-22: registered after the product and tech review lines (both approved with conditions, applied in the brief). Issue 150. Queue position `3g3`, before `IMP-059`. The brief awaits the owner's approval.
- 2026-12-22: amendment approved by the owner (conversation): `cyber-neo` as a second bounded upstream source (grep seeds, CWE/OWASP tag, test-first remediation of Critical and High findings). Slice 1 steps added.
