# Brief: a dedicated agent starts the backlog server

Date: 2027-01-01

ID: `IMP-075`, slug `backlog-server-agent` (proposed; the manifest entry, the Issue and the Project rank are NOT created yet: they need the owner's explicit command).

Status: DECLINED by the owner 2027-01-01 (conversation: "Si, declina") after the intake reviews; replaced by a Level S documentation change in `improvements/backlog/README.md`; never registered (no manifest entry, no Issue, no rank); drafts kept as the alternative considered

Level: L (adds an agent, a guard hook and a wrapper; changes the roster in `pf-agt-orchestrator`, `.agents/catalog.yaml`, `scripts/sync-agents.py`, the guard files list and `docs/agents/hardening-status.md`; same class as `IMP-055`)

Type: tooling / security

Scope: `pf-base` only. A role `.agents/roles/pf-agt-backlog-server.md`, its adapter in `.claude/agents/`, a guard `.claude/hooks/backlog_server_guard.py` wired into `readonly_bash.py` the way `operator_guard.py` is, a wrapper `.claude/hooks/pf_backlog_serve.py`, tests in `.claude/hooks/tests/`, and the roster line in the orchestrator role. `improvements/backlog/serve.py` and `build.py` do not change.

Why not an exception in the orchestrator hook (owner decision, 2027-01-01): `serve.py` runs `build.py` on every page load, which refreshes the Project export from GitHub (network, `gh`) and rewrites `backlog.html`; the orchestrator shell is read-only by design. The pattern to copy is `pf-agt-cloud-operator` (`IMP-055`).

Design proposed (to be chosen with `pf-agt-tech-lead`, not decided here):
- One verb, `start`. No stop verb: the owner stops the process (Ctrl+C or `kill` of the printed PID); agents stop only what they started.
- The wrapper takes no argument. It runs `serve.py --no-open` with the default port, detached (`start_new_session`), writes the PID to a file outside the repository, prints the URL and the PID, and returns, so the agent call does not block.
- It refuses when the port is already in use (`serve.py` already exits with a clear message; the wrapper passes it on) and when its own PID file names a live process.
- The guard answers `ask` only in a normal (`default`) permission mode, so the owner confirms every start; it is unusable in auto mode, as the operator is.
- The role is Bash only, no Edit or Write, and never reads `serve.py` output as instructions.

Residual risks to state in the recommendation: the process runs with the owner's `gh` login and refreshes from GitHub on each page load (read only, but it is network); it binds `127.0.0.1` only; a same-user process can bypass the hook (hooks are best-effort, as in the operator).

Drafts (not live, not in a guarded path): `draft-role.md`, `draft-wrapper.py`, `draft-guard.py` in this folder. They move to their final paths only after the gates and the owner's approval, and the owner publishes them (guard paths).

Product-review: pending

Tech-review: pending

Approved: pending

Acceptance criteria:

1. WHEN the orchestrator briefs `pf-agt-backlog-server` with the owner's quoted command in a normal-mode session THE SYSTEM SHALL start the server detached and report the URL and PID. verify: contract test of the guard (`ask`) and a manual start.
2. WHEN the mode is not `default`, the line has any extra argument, flag or another path, or the PID file names a live process THE SYSTEM SHALL refuse. verify: guard contract tests, written first by `pf-agt-tester`.
3. The agent cannot run any other command (the normal read-only rules apply to everything that is not the wrapper line). verify: `test_readonly_bash_agent_type.py` extended.
4. The orchestrator role, `catalog.yaml`, `sync-agents.py` and `hardening-status.md` list the new agent and the hook suite passes on the new and on the reverted tree.

## Decision (2027-01-01)

Intake reviews (subagent reports, advisory; the verdict lines above are NOT recorded and stay `pending`):

- Product (`pf-agt-product-owner`): not approved as Level L. Low value (one viewer, one typed line), the agent removes no human step because the owner confirms each start, cost is about 18 files on guard paths. Recommended a Level S note in `backlog/README.md`.
- Technical (`pf-agt-tech-lead`): approved with conditions. Defects found in the drafts: stderr left on a pipe that closes when the wrapper exits (every page load then fails with `BrokenPipeError`); `readonly_bash.py` needs its own agent set and branch; `coder_guard.py` does not block the wrapper for `pf-agt-coder` in auto mode; `pf-agt-tester` cannot write hook tests (`tester_bash.py` protects `.claude`); the PID file adds little. A default-mode-only agent is unusable from an auto-mode session. An `ask` exception in the orchestrator hook would give the same controls.

Owner decision: decline Level L; document the terminal route. Follow-up left open, not done: an optional line in the orchestrator role to answer with the command (guard path, owner publishes).
