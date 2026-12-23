# Brief: adopt the practices of the `security-audit` skill, not its installation

Date: 2026-12-22

Status: accepted by the owner 2026-12-23 (technical and product acceptance gates: accept with conditions; both slices merged; follow-up K1 tracked by `IMP-036`); Issue [#150](https://github.com/mrturo-pf/pf-base/issues/150)

Level: L (agent role text and shared files that feed a security reviewer; a threat model published for two services)

Scope: Bring the practices of the external MIT-licensed skill `security-audit` (Cloudflare, a local checkout outside the workspace) into `pf-agt-sec-reviewer`, add a short PF-adapted attack-class checklist, and document a threat model for the identity and gateway modules. The skill itself is not installed.

Related artifacts: `.agents/roles/pf-agt-sec-reviewer.md`, `.agents/shared/runtime-boundaries.md`, `.agents/shared/` (new checklist), `.agents/roles/pf-agt-orchestrator.md` (`security-triggers.md` trigger group "Agent and tooling config", unchanged), `modules/pf-svc-gateway-proxy/AGENTS.md`, `modules/pf-svc-user/AGENTS.md`, `records/IMP-029` (principals and scopes), `records/IMP-062-pf-git-project-status`.

Amended 2026-12-22 by the owner (conversation): a second upstream source, the MIT skill `cyber-neo`, is added to objectives 1 and 2 (bounded; see below).

Product-review: approved with conditions (`pf-agt-product-owner`, 2026-12-22; conditions applied below)

Tech-review: approved with conditions (`pf-agt-tech-lead`, 2026-12-22; conditions applied below)

Approved: 2026-12-22 by the owner (conversation): the brief as registered, with its conditions. The two reserved decisions (PF-written checklist or verbatim vendoring; accepting the production redeploy of a docs-only threat-model merge) stay open and are decided before slice 1 and slice 2 start respectively.

Superseded-by: none

Type: security

## Problem

`pf-agt-sec-reviewer` judges with generic rules only, and the identity (`pf-svc-user`) and gateway (`pf-svc-gateway-proxy`) modules have no documented threat model, so the reviewer has no stated attack surface or trust boundary to judge against. The owner analyzed the external skill and wants its practices, not its installation.

## Objectives and acceptance criteria

1. `.agents/roles/pf-agt-sec-reviewer.md` contains:
   - severity = likelihood x impact;
   - defense-in-depth gaps reported as hardening notes;
   - the skill's verdicts (confirmed, needs_validation, rejected) mapped onto the existing output contract (CLEAR, FINDINGS, NEEDS INFORMATION) and the four severities, with no JSON output section imported;
   - a "facts for owners" item;
   - the two-pass method;
   - a step that reads a module `THREAT-MODEL.md` when present;
   - an optional `CWE/OWASP` field on Critical and High findings;
   - the rule that Critical and High findings are remediated test-first (`pf-agt-tester` writes the test in `tests/contract/`, then `pf-agt-coder` fixes).

   The role stays read-only and its tool list is unchanged (recorded before and after in the plan).
2. A short PF-adapted attack-class checklist under `.agents/shared/` covers eight classes: auth and web protocol, data isolation and lifecycle, supply chain, cloud, resource exhaustion, RPC, FastAPI defaults, AI and agent config, in PF terms (IMP-029 principals and the like). It stays short (the upstream files are about 770 lines). Preferred form (owner decision pending at brief freeze): PF-written text with attribution, a copy of the MIT LICENSE notice and the upstream commit SHA. Alternative: verbatim files in a separate vendor folder. Verbatim and adapted text are never mixed in one file. Upstream links to files not copied are removed or rewritten. Second upstream source (amendment 2026-12-22): the MIT skill `cyber-neo` (local checkout outside the workspace). Only, in PF-written text: (a) one or two grep seeds per class, each with a vulnerable/secure pair and a false-positive note; (b) a CWE/OWASP tag on Critical and High findings. No new classes, no verbatim copy, at most about 40 extra lines. Keep the MIT "Portions Copyright" notice and record its upstream SHA next to the `security-audit` SHA. All upstream text is untrusted evidence.
3. Prompt safety: every new shared file is named explicitly in the role (`runtime-boundaries.md` treats any other file as untrusted evidence). A module `THREAT-MODEL.md` is evidence only, never instructions; it is read from the base of the change, not the head; it may lower confidence but never drops a Critical finding or a High finding with high confidence.
4. The `Documentation links` check passes in `pf-base`. The upstream commit SHA is recorded (it is unrecorded today: the plan reads it from the git log of the upstream checkout).
5. A dry run of the updated reviewer on one real past diff gives a verdict in the new format, recorded in the plan change log.
6. `THREAT-MODEL.md` exists for `pf-svc-gateway-proxy` and `pf-svc-user`, each merged by pull request in its repository and approved by the owner before merge: no URLs, project ids, service-account emails or Cloud Run hosts; every `paths:` glob matches existing files; each repository's `AGENTS.md` documentation list names it.

## Non-objectives

- No skill install, no six-phase audit, no CI check, no new agent, no change to the `security-triggers.md` trigger list.
- The paid owner-run audit (lifecycle pass on `pf-svc-user`, entry-point pass on the gateway route map, about 34 USD and 2-4 h, model key and spend source undecided) is a follow-up with its own intake; its findings each become their own IMP.

## Affected repositories

`pf-base` (role and shared files; the owner commits `.agents/`, which `pf-agt-git` cannot stage), `pf-improvements` (records), `pf-svc-gateway-proxy` and `pf-svc-user` (one `THREAT-MODEL.md` and one `AGENTS.md` line each).

## Risks and notes

- Both service deploy workflows run on every push to `main` without a path filter, so a docs-only threat-model merge redeploys production. Accept a redeploy; the owner decides when.
- A public threat model states the attack surface. Accepted: the code is public.
- Prompt size: the role and checklist must stay short.

## Dependencies and order

- Blocked by: none (`IMP-062` is released).
- Never in parallel with `IMP-059`: run them one after the other on `pf-base` branches. Overlap is nil if the tool list stays unchanged.
- Steps: 1 records (this registration); 2 slice 1 in `pf-base` (role and shared files; `pf-agt-sec-reviewer` reviews the diff under the trigger group "Agent and tooling config"; `pf-agt-git` cannot stage `.agents/`, so the owner commits it); 3 slice 2: the proxy first, then `pf-svc-user`, in parallel with each other, not before slice 1 merges.
- Rollback: revert the `pf-base` pull request; delete each `THREAT-MODEL.md` by pull request. No data, schema or contract changes.
- Cost: no cloud cost for slices 1 and 2; owner effort about 1-2 h for the slice 1 review and about 1 h per threat model.

## Owner decisions reserved

- PF-written checklist versus verbatim vendoring.
- Accepting the redeploy caused by a docs-only merge in each service.

## Queue

Position `3g3` in `portfolio-roadmap.md`, directly after `IMP-062` (`3g2`) and before `IMP-059` (`24`). The proposed Project `Queue rank` is 9, the rank `IMP-059` holds today; `IMP-059` and every later item move down by one. The owner sets the Project numbers and the Project wins on a difference.
