# Brief: agent naming convention (`pf-agt-*`)

Date: 2026-12-21

Status: released 2026-12-22 (both phases merged, accepted by the owner; see the plan change log); Issue [#139](https://github.com/mrturo-pf/pf-base/issues/139); the owner sets the Project Status

Level: L (proposed: agent configuration and guard files across `pf-base`; runs `pf-agt-sec-reviewer`)

Scope: Rename the 14 project agents (13 at registration, plus `pf-cloud-operator` by Amendment 1) to the `pf-agt-*` prefix and give the ambiguous ones a role-and-object name, in two phases.

Related artifacts: `.agents/roles/`, `.agents/catalog.yaml`, `.claude/agents/`, `.claude/hooks/` (`readonly_bash.py` allowlists), `scripts/sync-agents.py`, `.wibey/agents/`; `records/IMP-055-cloud-operator-agent`, `records/IMP-059-code-puppy-enforcement`, `records/IMP-060-orchestrator-project-management`

Approved: 2026-12-21 by the owner (conversation): the names, the two phases, the order and the scope below; Amendment 1 (the 14th agent, `pf-cloud-operator`) approved 2026-12-22 by the owner (conversation); acceptance of phase 2 and the release approved 2026-12-22 by the owner (conversation), with the waiver of condition 2 recorded in the plan

Superseded-by: none

Type: process

## Objective

`pf-` alone is also the prefix of the repositories (`pf-svc-*`, `pf-ops-*`, `pf-db`), so an agent name can read as a service. `pf-agt-` makes the kind explicit, matching the three-letter convention. Several names also do not say what the agent does (`pf-reviewer` is one of three reviewers; `pf-thinker`, `pf-reader`).

## Name map

| Current | New | Phase |
| --- | --- | --- |
| `pf-orchestrator` | `pf-agt-orchestrator` | 1 |
| `pf-architect` | `pf-agt-architect` | 1 |
| `pf-product-owner` | `pf-agt-product-owner` | 1 |
| `pf-tech-lead` | `pf-agt-tech-lead` | 1 |
| `pf-tester` | `pf-agt-tester` | 1 |
| `pf-coder` | `pf-agt-coder` | 1 |
| `pf-git` | `pf-agt-git` | 1 |
| `pf-cloud-operator` | `pf-agt-cloud-operator` | 1 (Amendment 1) |
| `pf-reviewer` | `pf-agt-diff-reviewer` | 2 |
| `pf-security-reviewer` | `pf-agt-sec-reviewer` | 2 |
| `pf-domain-reviewer` | `pf-agt-finance-reviewer` | 2 |
| `pf-reader` | `pf-agt-code-explorer` | 2 |
| `pf-cloud-reader` | `pf-agt-cloud-auditor` | 2 |
| `pf-thinker` | `pf-agt-planner` | 2 |

## Phases

1. **Prefix only** for the eight names that are already clear (the seven above plus `pf-cloud-operator`, Amendment 1). Not purely mechanical: it includes `pf-coder`, `pf-tester`, `pf-git` and `pf-cloud-operator`, the four agents the hooks treat specially, so it is the security-heavy phase.
2. **Prefix and new name** for the six ambiguous ones, after phase 1 is merged and accepted.

Each phase is one `pf-base` pull request, plus docs-only pull requests in `pf-improvements` and in the modules that cite the names (`pf-svc-gateway-proxy`, `pf-db`), merged right after it (four repositories), and the orchestrator, hooks and adapters must move together inside a phase: a half-renamed roster breaks delegation.

## Non-objectives

- Historical records under `records/` are not rewritten (stable IDs and artifact history). This brief's name map is the equivalence table readers use for them.
- Not renamed, because they are not agent names: the config directories `pf-agent-gcloud` and `pf-agent-neon`, the cloud wrapper's views (`pf-agent-read*`), and repository names.
- No change to any agent's permissions or behavior.

## Known risks

- The hooks match exact agent-type strings (for example the allowlists and `OWN_HOOK_AGENTS` in `.claude/hooks/readonly_bash.py`, `git_guard.py`, `tests_only.py`, and their tests). An unrecognised name is treated as unknown, so a missed string either blocks the agent or drops its guard. Each phase must have a test that every roster name is known to every hook that lists names.
- Guard files are edited only at the owner's order; `pf-coder` cannot edit them, so the owner runs or authorizes those edits and `python3 scripts/sync-agents.py`.
- Other runtimes keep copies (`.wibey/agents/`, Code Puppy, `IMP-059`): they need the same rename, and the change must not run in parallel with `IMP-055`, `IMP-059`, `IMP-060` (same role files, adapters and `sync-agents.py`).
- Open sessions and the user's memory or reminders cite old names; the table above covers that.

## Acceptance

1. Every roster name appears only in its new form outside `records/` and this table.
2. The guard tests pass, including a roster-vs-hooks consistency test.
3. `python3 scripts/sync-agents.py` produces no diff.
4. A delegation round trip works for each renamed agent after each phase.

## Conditions from the intake reviews

Blocking (technical, `pf-tech-lead`):

1. Phase 1 changes the `GUARD_FILES` regex in `.claude/hooks/hook_shell.py` to `pf-agt-git.md` and adds a test that the protected role path exists in the real repository. Otherwise the renamed role file is unprotected while the tests stay green.
2. `scripts/sync-agents.py` asserts that `CLAUDE_ONLY` is a subset of `EXPECTED` and that the `.wibey/agents` set equals `EXPECTED - CLAUDE_ONLY`. Old-name `.wibey` files are deleted in the same phase.
3. No aliases: old names are removed from every hook set. A test treats each old name, and the variants `pf-agt-coder-2` and `PF-AGT-CODER`, as unknown agent types that get the full read-only check.
4. The roster consistency test is in scope for each phase. It extends `test_agents_hook_drift.py` to check that the frontmatter `name:` equals the file stem; that `.claude/agents`, `.agents/roles`, `catalog.yaml` and `EXPECTED` match; that `OWN_HOOK_AGENTS`, `PF_GIT`, `CLOUD_READER` and `CLAUDE_ONLY` are in the roster; and that the orchestrator's `Agent(...)` list equals the roster minus itself.
5. Guard files are edited, staged and committed by the owner or the main session, not by `pf-git` (`git_guard.py` refuses to stage them).
6. Acceptance criterion 1 gets a command and an exclusion list: `records/`, historical slugs (for example `IMP-058-pf-git-issue-operations` in `improvements.json`, `index.md`, `generated/`), dated roadmap notes, and deliberate adversarial strings in tests. Excluded by name (owner decision, 2026-12-22, Amendment 1): `records/IMP-029-scheduler-workload-authentication/contract.md` line 235 keeps `pf-cloud-operator` as written; the contract is not amended and readers use the name map of this brief.
7. The `pf-improvements` and module doc pull requests merge right after the `pf-base` one, and an explicit search for `.agents/roles/pf-` URLs replaces the link check, which skips `https://` links.
8. Follow-up for the owner: Code Puppy configuration outside the repository, memory and reminders.

Product (`pf-product-owner`):

9. Never in parallel with `IMP-055`, `IMP-058`, `IMP-059` or `IMP-060`.
10. Phase 2 starts only after phase 1 is merged and accepted, with a delegation round trip per renamed agent.
11. Per phase, a guard test per guarded agent (coder, git, tester, code-explorer, cloud-auditor) shows the guard still applies under the new name; the result goes in the plan.
12. The plan lists the Code Puppy copy and configuration (in scope, see the owner decisions) and who renames each piece.

## Owner decisions (2026-12-21, conversation)

- Order: directly after `IMP-060` and before `IMP-059` (Project rank 8; `IMP-059` moves to 9). The owner sets the Project rank. Starts only after `IMP-060` is released (`IMP-055` slice 1a closed 2026-12-21, with owner waivers).
- Equivalence table: in `.agents/README.md` first; if that does not fit, in the plan.
- Code Puppy: renaming the agents for Code Puppy is in scope of `IMP-061` (the `.wibey/agents` adapters and any Code Puppy configuration that names an agent); `IMP-059` builds its enforcement on the final names. The plan must locate the configuration that lives outside the repository, which this review could not verify.
- Phase 1 is released on its own as a first release (own pull request, own acceptance); phase 2 follows without other agent-configuration work in between.

## Amendment 1: `pf-cloud-operator` joins the rename (proposed 2026-12-22; not approved)

Status: approved 2026-12-22 by the owner (conversation, "Excluye la línea 235 por nombre y aprueba la enmienda"), after the product and technical reviews below (both approved with conditions). The conditions below apply to phase 1. The header lines it changes (scope, phase 1, name map, exclusion list) were updated in the same change.

Reason: `pf-cloud-operator` (`IMP-055`, slice 1a, closed 2026-12-21) was added after this brief was written. The roster has 14 agents, not 13, and the operator is the only agent that mutates cloud state.

Decision proposed:

| Current | New | Phase |
| --- | --- | --- |
| `pf-cloud-operator` | `pf-agt-cloud-operator` | 1 |

Why phase 1, prefix only: the name already says role and object, so it is not ambiguous; the hooks treat it specially (`OPERATOR_AGENTS`, its guard and its wrapper), so it belongs to the security-heavy group, and leaving it for phase 2 would keep its guard under the old name for the whole of phase 1. It pairs with `pf-agt-cloud-auditor` (phase 2): the auditor reads, the operator mutates. `pf-agt-scheduler-operator` was rejected because the name would tie the agent to slice 1a; slice 1b (Cloud Run deploys) is not ranked.

Changes to this brief if approved:

- Wherever the brief says 13 agents it means 14; phase 1 has eight agents (the seven above plus the operator).
- Condition 1: the `GUARD_FILES` regex in `.claude/hooks/hook_shell.py` covers both `pf-agt-git.md` and `pf-agt-cloud-operator.md`; the test that the protected role paths exist in the real repository covers both.
- Condition 4: the roster consistency test also checks `OPERATOR_AGENTS`.
- Condition 3: the old name `pf-cloud-operator` is removed from every hook set, with the same unknown-agent test and variants (`pf-agt-cloud-operator-2`, `PF-AGT-CLOUD-OPERATOR`).
- Condition 11: the guard test per guarded agent adds the operator (its Bash guard and the wrapper refusal message) under the new name.
- Conditions 2 and 12: no `.wibey/agents` or Code Puppy copy exists for it (it is `CLAUDE_ONLY`), so nothing to rename there; the plan records that.
- Known strings to move (from a search on 2026-12-22, not exhaustive; slice 0 inventories them): `OPERATOR_AGENTS` in `readonly_bash.py`; `operator_guard.py`; `pf_cloud_operate.py`; the message in `coder_guard.py`; `GUARD_FILES` in `hook_shell.py`; `catalog.yaml`; `sync-agents.py` (`EXPECTED`, `CLAUDE_ONLY`); the orchestrator's `Agent(...)` list and role; `.agents/README.md`; `.agents/shared/runtime-boundaries.md`; `docs/agents/hardening-status.md`; `test_operator_guard.py`; `test_coder_guard_cloud_wrapper.py`.
- Not renamed: the configuration directory `pf-agent-operator` (already covered by the `pf-agent-*` non-objective); historical records of `IMP-055`.

Risks: the operator's live probes were waived by the owner when `IMP-055` closed, so the rename cannot be checked against a prior live run; the delegation round trip after phase 1 runs in a normal (default) permission mode session, as the agent requires, and each operation needs the owner's confirmation.

Open for the owner: approve or reject the amendment; if rejected, the operator keeps its current name and the registry says so.

### Amendment 1: reviews and decisions (2026-12-22)

Product review (`pf-product-owner`, 2026-12-22): APPROVED WITH CONDITIONS. Technical review (`pf-tech-lead`, 2026-12-22): APPROVED WITH CONDITIONS, no disagreement. The rename keeps the operator guard intact: the name is keyed only in `OPERATOR_AGENTS`; a stale entry there fails safe (the agent cannot operate), a stale `GUARD_FILES` fails open (the role file loses write protection with the tests green), so the real-path test of condition 1 is the key control. The owner approved it the same day.

Owner decision (conversation, 2026-12-22), wrapper: option (b). `.claude/hooks/pf_cloud_operate.py` is renamed (its docstring names the agent), which changes its sha256, so the wrapper refuses every operation until the owner re-pins `wrapper.sha256`. The plan therefore gets two [OP] steps for the owner: re-pin right after the phase 1 merge, and again after any rollback. Because the pin is then exercised, the operator round trip includes one real Scheduler pause and resume on the owner's confirmation (tech review, condition 5), not only the non-mutating checks.

Blocking conditions to apply when the owner approves (from both reviews):

1. The wrapper re-pin steps above, in the plan and in the rollback.
2. `improvements/workflow.md:576` joins the phase 1 `pf-improvements` docs pull request. The owner still decides about `records/IMP-029-scheduler-workload-authentication/contract.md:235` (a live contract, not history): amend it, or exclude it by name in the exclusion list of condition 6.
3. The old-name test for the operator sends the exact wrapper line in `default` mode with `agent_type` set to `pf-cloud-operator` and the two variants, and expects a block, not `ask`.
4. The real-path test covers `.agents/roles/pf-agt-cloud-operator.md` and asserts that the old path no longer exists; the roster test also asserts that `OPERATOR_AGENTS`, `CLAUDE_ONLY` and the `CLAUDE_PROBES` keys are subsets of `EXPECTED`.
5. The operator round trip is a named step of the phase 1 release: start under the new name, the sandbox probe is rejected, an alias not on the list is refused before asking, and one real pause and resume confirms the re-pin. If the owner waives any of it, the waiver is written in the plan.
6. The brief header lines the amendment changes were updated on approval (scope "13 agents", "seven names", the name map row) and the plan is changed throughout, not only its change log (slice 0, phase 1 heading and agents list, guard test, `GUARD_FILES` step, round trip).

Follow-ups: the plan lists the `CLAUDE_PROBES` key and the role heading; the owner renames the operator in memory and reminders (condition 8). Rollback: revert the whole `pf-base` pull request (a partial revert can leave `GUARD_FILES` mismatched, which fails open), then the docs pull requests, then re-pin the wrapper, and restart open sessions.

Decided by the owner on 2026-12-22: the wrapper is renamed (option b); the `IMP-029` contract line is excluded by name and not amended; the amendment is approved. Still open for the owner: whether to waive any part of the operator round trip (none is waived; condition 5 stands as written).
