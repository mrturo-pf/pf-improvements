# Brief: agent naming convention (`pf-agt-*`)

Date: 2026-12-21

Status: registered 2026-12-21 after the intake gates (pf-product-owner and pf-tech-lead: approved with conditions, applied below); Issue [#139](https://github.com/mrturo-pf/pf-base/issues/139); the owner sets the Project rank; the plan is still to be written

Level: L (proposed: agent configuration and guard files across `pf-base`; runs `pf-agt-sec-reviewer`)

Scope: Rename the 13 project agents to the `pf-agt-*` prefix and give the ambiguous ones a role-and-object name, in two phases.

Related artifacts: `.agents/roles/`, `.agents/catalog.yaml`, `.claude/agents/`, `.claude/hooks/` (`readonly_bash.py` allowlists), `scripts/sync-agents.py`, `.wibey/agents/`; `records/IMP-055-cloud-operator-agent`, `records/IMP-059-code-puppy-enforcement`, `records/IMP-060-orchestrator-project-management`

Approved: 2026-12-21 by the owner (conversation): the names, the two phases, the order and the scope below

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
| `pf-reviewer` | `pf-agt-diff-reviewer` | 2 |
| `pf-security-reviewer` | `pf-agt-sec-reviewer` | 2 |
| `pf-domain-reviewer` | `pf-agt-finance-reviewer` | 2 |
| `pf-reader` | `pf-agt-code-explorer` | 2 |
| `pf-cloud-reader` | `pf-agt-cloud-auditor` | 2 |
| `pf-thinker` | `pf-agt-planner` | 2 |

## Phases

1. **Prefix only** for the seven names that are already clear. Not purely mechanical: it includes `pf-coder`, `pf-tester` and `pf-git`, the three agents the hooks treat specially, so it is the security-heavy phase.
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
6. Acceptance criterion 1 gets a command and an exclusion list: `records/`, historical slugs (for example `IMP-058-pf-git-issue-operations` in `improvements.json`, `index.md`, `generated/`), dated roadmap notes, and deliberate adversarial strings in tests.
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
