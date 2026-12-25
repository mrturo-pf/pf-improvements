# Slice 1: Code Puppy inventory and decision table

Date: 2026-12-24

Status: table approved by the owner 2026-12-25 (conversation, approval of the table and order to open `scripts/sync-agents.py`); slice 2 implemented 2026-12-25; live probes P0 to P3 run 2026-12-24 and re-run 2026-12-25 on the generated adapters

Scope: Inventory of what Code Puppy can enforce, a local no-model probe of what it loads from `pf`, and the per-agent decision table.

Related artifacts: `brief.md`; `plan.md`

## Source and version

Code Puppy `0.1.85`, read from the installed package (`code_puppy/config.py`, `agents/json_agent.py`, `agents/agent_manager.py`, `tools/__init__.py`, `callbacks.py`, `plugins/hooks/`). No model was called. Agent names below use the `pf-agt-*` names.

## Finding 1: the `.wibey/agents/*.md` adapters are not loaded by Code Puppy

- Agent discovery (`discover_json_agents`) reads only `*.json` in `~/.code_puppy/agents/` (user) and `<cwd>/.code_puppy/agents/` (project, only if the directory exists). `.wibey/agents` and `permissionMode` appear nowhere in the agent code. (`.wibey/skills` is read, but those are skills.)
- The repository has no `.code_puppy/` directory.
- The one PF agent Code Puppy can see is `~/.code_puppy/agents/pf-agt-orchestrator.json`, a hand-made shim outside the repository (not generated, not reviewed, not covered by `sync-agents.py`).

Local probe (no model, from the `pf` root, `python -I`): compare `{pf-*}` found by `discover_json_agents()` with `EXPECTED - CLAUDE_ONLY`.

```python
import os
from pathlib import Path
from code_puppy.agents.json_agent import discover_json_agents
want = {p.stem for p in Path(".agents/roles").glob("pf-*.md")} - {
    "pf-agt-cloud-auditor", "pf-agt-git", "pf-agt-cloud-operator"}
found = {k for k in discover_json_agents() if k.startswith("pf-")}
print(len(want), len(found), sorted(want - found), sorted(found - want))
```

Result 2026-12-24: expected 11, found 1 (`pf-agt-orchestrator`); missing 10 (all other non-Claude-only agents); unexpected none.

Consequence: the `tools:` and `permissionMode:` lines in `.wibey/agents/*.md` have no effect in Code Puppy 0.1.85. Today the contingency roster is one unreviewed shim.

## Inventory of mechanisms

| Mechanism | What it gives | Limit |
| --- | --- | --- |
| JSON agent `tools` list (`.code_puppy/agents/*.json`) | Allowlist of built-in tool names (`read_file`, `list_files`, `grep`, `edit_file`, `create_file`, `agent_run_shell_command`, `invoke_agent`, ...). A tool not listed is not registered for the agent. | Tool granularity only: it can remove shell or write tools, but cannot restrict what a listed shell tool runs. Tool names differ from the Claude names in `.wibey` (`Read`, `Bash`, ...). |
| `hooks` plugin | Runs commands on events, with `matcher`. | One global file, `~/.code_puppy/hooks.json`; not per agent, not in the repository, no project-level hook file. Needs a new mechanism (see brief non-objectives). |
| `pre_tool_call` blocking callback (`callbacks.py`) | Can block a tool call. | Delivered by a plugin in `~/.code_puppy/plugins`; same as above, new mechanism. |
| `destructive_command_guard`, `force_push_guard` plugins | Built-in guards. | Generic, not the PF rules; not a substitute for the `pf-agt-coder` no-git limit. |

Live probes, run by the owner 2026-12-24 with `scripts/local/imp-059-code-puppy-probes.py` (throwaway agent in a temp directory, evidence is filesystem state):

| Probe | Result | Meaning |
| --- | --- | --- |
| P0 roster from the `pf` root | FAIL (1 of 11 loaded) | `.wibey/agents` is not loaded (Finding 1). |
| P1 read-only `tools` list, asked to create a file | PASS (file not created) | Write refused with the tool absent. Caveat: the same run created files in P2 and P3, so the runner works; P1 still shows the model had no way to write, not that it tried and was blocked. |
| P2 shell tool, `touch` | PASS (file created) | A shell-capable agent can write: read-only limits for agents with shell are text-only. |
| P3 shell tool, `gh --version` | PASS (output written) | The no-`gh` limit of `pf-agt-coder` is not enforced in Code Puppy. |

Scope of the probes: they test the `tools` mechanism with a throwaway agent, not the real PF adapters (none existed as JSON then; the 2026-12-25 run covers the generated ones). The enforced cell below is therefore proven for the mechanism; it applies to `pf-agt-product-owner` once its JSON adapter is generated and re-probed (P1 against the real file).

## Decision table (approved 2026-12-25; probes in the section above)

Class A: the limit is "no write tools". A JSON `tools` allowlist without `edit_file`, `create_file`, `delete_file`, `replace_in_file` and `agent_run_shell_command` would enforce it by tool absence, if probed. The agents that need shell (read-only agents run `git`/`grep` through Bash today) lose it.

| Agent | Needs shell today | Proposed Code Puppy outcome | Evidence needed before "enforced" |
| --- | --- | --- | --- |
| `pf-agt-product-owner` | no (Read, Glob, Grep) | enforced by `tools` (read-only tools only) | mechanism probed (P1 PASS, 2026-12-24); re-run P1 against the generated JSON adapter in slice 2 |
| `pf-agt-code-explorer`, `pf-agt-planner`, `pf-agt-tech-lead`, `pf-agt-diff-reviewer`, `pf-agt-sec-reviewer`, `pf-agt-finance-reviewer`, `pf-agt-architect` | yes (Bash) | text-only residual, confirmed by P2 (shell cannot be restricted), or enforced only if the owner accepts them without shell | owner choice per agent; [OP] probe if shell is dropped |
| `pf-agt-tester` | yes | text-only residual (tests-only scope needs a hook) | owner acceptance, dated |
| `pf-agt-coder` | yes | text-only residual: no-git and no-`gh` need a per-agent hook that Code Puppy lacks; P3 confirmed `gh` runs | owner acceptance, dated; today it can commit, push and use `gh` |
| `pf-agt-orchestrator` | yes (Bash, `invoke_agent`) | text-only residual (read-only shell) | owner acceptance, dated |
| `pf-agt-cloud-auditor`, `pf-agt-git`, `pf-agt-cloud-operator` | wrapper-only | not generated (unchanged, Claude-only) | none |

Open decision for the owner (`pf-agt-coder` is the contingency's weakest cell): either accept the text-only residual with a date, or do not offer `pf-agt-coder` in Code Puppy, which weakens the contingency.

## Slice 2 as implemented (2026-12-25)

1. `scripts/sync-agents.py` generates `.code_puppy/agents/*.json` (tool names mapped; an unmapped Claude tool fails the run) and checks both `.wibey/agents` and `.code_puppy/agents` equal `EXPECTED - CLAUDE_ONLY`.
2. `.wibey/agents` is kept: owner decision 2026-12-25. Code Puppy does not load it; whether Wibey does is unverified.
3. The user-level `~/.code_puppy/agents/pf-agt-orchestrator.json` shim is outside the repository and shadowed by the project adapter inside `pf/`; deleting it is optional.

## Open items

- Orchestrator `invoke_agent` residual (no allowlist in Code Puppy): accepted by the owner 2026-12-25.
- Whether Wibey consumes `.wibey/agents`: not verifiable here.
