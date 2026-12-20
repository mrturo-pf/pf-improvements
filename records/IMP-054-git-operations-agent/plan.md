# Plan: git operations agent

Date: 2026-12-14

Status: released 2026-12-20 (slices 3 to 5 done; follow-ups below are owned by the owner)

Level: L

Scope: Ordered slices to move git writes and `gh pr create` from `pf-coder` to a dedicated git agent; provisional until the brief is frozen.

Related artifacts: `brief.md`; `records/IMP-053-cloud-read-agent/plan.md`

Approved: 2026-12-19 by the owner (conversation, "Apruebo"), with the conditions of the product, technical and security reviews recorded in `recommendation.md` ("Gate results") and the amendments of `contract.md` section 11

Superseded-by: none

Effort estimate: about 0.5 to 1 day (inferred).

## Dependencies

- Blocked by: `IMP-029` closed and `IMP-053` closed or not started (roadmap position). Met 2026-12-18: `IMP-029` is released and `IMP-053` was accepted and closed (both slices), so the serialization in `pf-base` no longer holds this item.
- Never in parallel with `IMP-053` (same `pf-base` files: `.claude/hooks/readonly_bash.py`, `.claude/settings.json`, `.agents/catalog.yaml`, the orchestrator roster, `runtime-boundaries.md`, `scripts/sync-agents.py`).
- Blocks: none registered.
- Guard files (`.claude/hooks/readonly_bash.py`, `coder_guard.py`, `.claude/settings.json`, `.claude/agents/pf-coder.md`, the new git guard, and the hook tests) cannot be written by `pf-coder` (`docs/agents/hardening-status.md`). Those edits are marked [OP]: the owner applies them, or the main session applies them only after the owner explicitly and narrowly opens the guard for that slice (as was done for the `IMP-029` runner tests). `pf-coder` does only the non-guard files. This applies to slices 2 and 3.
- Code Puppy: the git agent is NOT generated for Code Puppy until enforcement exists there; `pf-coder` keeps its current text-only rules.

## Slices

Each slice is sized for one `pf-coder` run unless marked [OP] (owner action).

### Slice 1: contract and live investigation checks (first)

- [x] Done 2026-12-18 (read-only `gh api` reads by the main session at the owner's order): all 11 PF repositories (`pf-base`, `pf-db`, `pf-svc-reference`, `pf-svc-income`, `pf-svc-gateway-proxy`, `pf-svc-user`, `pf-sheets`, `pf-svc-common`, `pf-ops-billing`, `pf-postman`, `pf-improvements`) have `enforce_admins` enabled on `main`, between 2 and 4 required status checks, force pushes disallowed and deletions disallowed. Branch protection therefore applies to the owner's own account too: a mistaken `git push origin main` is rejected server-side. Not checked: the rulesets of the organization, and whether `pf-db` and `pf-svc-common` require the same checks as the others.
- [x] Checked 2026-12-18 (the file is gitignored; only allow-rule names were read): `gh` is limited to `gh run list *` and `gh pr create *`, as decided on 2026-12-18; `git commit`, `git push` and every other `gh` form are not allowed without a prompt. Finding: `git add *` and `git checkout *` are allowed without a prompt on the owner's machine; `git checkout *` includes forms that discard working-tree changes (`git checkout .`, `git checkout -- <path>`). Decide with the contract whether to narrow them (owner).
- [~] Drafted 2026-12-18 in `contract.md` (not approved as a whole; the owner agreed on five proposals, see section 9). Original item: write the contract: allowed git subcommands per agent, the refusal list for push, the staged-set rule, and the `gh pr create` form.
- [x] Probe whether the confirmation prompt appears for `git commit`, `git push`, and `gh pr create`; otherwise keep the "not verified" wording. (done 2026-12-19 outside auto mode, see slice4-probes.md)
- Exit: findings recorded in sanitized form; contract written.

### Slice 2: unknown-agent fail-closed (verify; land only if `IMP-053` did not)

- [x] Verified 2026-12-18 against `pf-base` `main` and by live probes (`touch` denied in `general-purpose` and `Explore`; `pf-coder` unaffected): `IMP-053` landed it in `pf-base` #123 and #124. The design differs from the one this item describes: `readonly_bash.py` now passes only `pf-coder` and `pf-tester`, a drift test (`test_agents_hook_drift.py`) requires every Bash-capable agent to carry a known guard, and the hook is registered session-wide in `.claude/settings.json` (the frontmatter hooks of the `pf-*` agents never fire in built-in subagents), with the plain main thread, which carries neither `agent_id` nor `agent_type`, left unguarded. Re-verify that design when writing the git guard, and `pf-tester` has no live probe. Original wording: only if it did not, land it (or a drift test requiring every Bash-capable agent to carry its own guard) as [OP], since it is a guard file.
- Exit: fix present; hook tests pass; an unknown agent type is probed live and gets the full check. Met for the existing fix 2026-12-18.

### Slice 3: one `pf-base` pull request

- [x] Non-guard files (`pf-coder`): new role file for the git agent (Bash only) and the `pf-coder` role text. (done 2026-12-19, pf-base #129)
- [x] [OP] Guard-file edits, applied by the owner or by the main session after the owner opens the guard for this slice: the git agent's own git guard, `GUARD_FILES`, `coder_guard.py` and `settings.json` (remove git writes and `gh pr create` from `pf-coder`), the adapters under `.claude/agents/` including `pf-coder.md`, and the hook tests. `pf-coder` keeps read-only git. (done 2026-12-19, pf-base #129)
- [x] Update the orchestrator roster and delegation rules, `runtime-boundaries.md`, root `AGENTS.md` (shared rule, pre-push section, step 8), `.agents/catalog.yaml`, `.agents/README.md`, `docs/agents/hardening-status.md` items 8 and 9, and `docs/agents/scope-check-proposal.md`; regenerate adapters with `scripts/sync-agents.py`, with no Code Puppy output for the git agent. (done 2026-12-19, pf-base #129)
- [x] [OP] Flip `test_settings_guard.py` and update `test_coder_guard*.py` and `test_git_writes_blocked.py` in the same pull request (guard tests). (done 2026-12-19, pf-base #129)
- Exit: guard-file edits applied under [OP]; hook suite passes on the new tree and on the reverted tree; documentation checks pass; no document says `pf-coder` runs git or pull request operations; no Code Puppy output for the git agent.

### Slice 4: live probes after session restart [OP]

- [x] `pf-coder` attempts `git commit`, `git push`, and `gh pr create`: each rejected live. (done 2026-12-19, see slice4-probes.md)
- [x] The git agent commits, pushes a feature branch, and opens a draft pull request in a probe repository (sanitized transcript below); it refuses the same without an explicit user command and refuses force-push, deletion, and any push to `main`. (done 2026-12-19, see slice4-probes.md; the `ask` was unresolved in the first run and settled by the repeat outside auto mode on 2026-12-19; the missing-command refusal is procedural, not enforced by the hook)
- [x] Write probes target something that would otherwise succeed. (done 2026-12-19 for the `pf-coder` probes and the `pf-git` commit control; the `pf-git` push was refused by the remote check, see slice4-probes.md)
- Exit: transcript recorded; the Code Puppy git limits recorded as text-only, follow-up owner `pf-base`, owner.

### Slice 5: close-out

- [ ] Update the coordination Issue; the owner records the acceptance.

## Rollout and rollback

Rollout: one `pf-base` pull request adds the git agent and removes git from `pf-coder` together; a merge deploys nothing; sessions must restart. Rollback: revert the pull request; the hook suite must pass on the reverted tree.

## Validation checklist

- [x] Hook tests pass on the new and the reverted tree. (new tree: 1182 passed; reverted tree, the `pf-base` tree before #129 exported with `git archive`: 1086 passed; both 2026-12-19)
- [x] `python3 scripts/sync-agents.py` output consistent. (regenerated with no diff on 2026-12-19)
- [x] Documentation links and language checks pass. (check_docs 0 findings, markdown and comments language checks passed, 2026-12-19)
- [x] No account ID, token, or credential in any transcript. (keyword scan of `slice4-probes.md` and `plan.md` for tokens, keys, account numbers and local paths found none, 2026-12-19)

## Follow-ups

- Code Puppy enforcement for every agent: `pf-base`, owner.
- Re-probe the `ask` prompt inside auto mode: owner (done 2026-12-20, see the change log; which step prompts stays unrecorded).
- Check the organization rulesets: owner (done 2026-12-20, see the change log).
- Fine-grained `gh` token replacing the broad one: closed 2026-12-20 as an accepted residual (the owner keeps the current token; the stored token scopes are noted in `docs/agents/hardening-status.md`).
- Optional read-only `gh run list` for the pre-push check: owner.

## Probe transcript

See [`slice4-probes.md`](slice4-probes.md). Outcome: the refusals, the `pf-coder` rejections and the draft pull request #153 passed; the `ask` answer was unresolved in that run and settled later (see the last 2026-12-19 entry).

## Change log

- 2026-12-14: registered after intake review; owner approved the intake in conversation; Approved remains pending until the brief is frozen.
- 2026-12-18: the technical gate of `IMP-053` found that the per-machine `.claude/settings.local.json` (gitignored) allows `Bash(gh run *)` and `Bash(gh pr *)` without a prompt, although `docs/agents/hardening-status.md` records `gh run *` as removed on 2026-12-13. `gh pr *` covers `gh pr merge`, which the shared rules reserve to the user. This is the slice 1 check on `settings.local.json`. Owner decision, interim measure on the owner's machine: replace them with `Bash(gh run list *)` and `Bash(gh pr create *)` (the owner applies it); the dedicated git agent makes the interim measure unnecessary.
- 2026-12-18: `IMP-053` was accepted and closed; its unknown-agent fail-closed fix (slice 2 here) is verified present and probed live, with a different design than this plan describes (see slice 2). The `Claude-only` exclusion of the Code Puppy adapter now exists in `scripts/sync-agents.py` (`CLAUDE_ONLY`) and can be reused for the git agent. Still open for this item: the `settings.local.json` `gh` permissions check and everything else; nothing else here is done by `IMP-053`.
- 2026-12-18: slice 1 checks on branch protection and `settings.local.json` done (see slice 1); the contract and the confirmation-prompt probe remain. Process note: this item has a brief and a plan but no recommendation and no decision gate yet (`Approved: pending`), so slices 3 and 4 (guard-file edits) must wait for the recommendation, its product and technical gates, and the owner's approval.
- 2026-12-18: `contract.md` drafted (slice 1). It finds that the current `pf-coder` hook does not block `git push origin main` locally, so only branch protection stops it; the new guard must. Still open: the confirmation-prompt probe, the owner's answers, the recommendation and the gates.
- 2026-12-18: the owner agreed on the five proposals of `contract.md` section 9: remove `git checkout *` from the local settings, allow `fetch` and `pull --ff-only` only, refuse `--amend`, make the git agent's hook ask on every `push` and `gh pr create`, and run the gates now through the orchestrator after the recommendation. Next: merge #146 and #147, then the `pf-thinker` recommendation.
- 2026-12-18: `recommendation.md` drafted by `pf-thinker` (draft for the gates, not approved): recommends a separate `git_guard.py` called from `readonly_bash.py` for the agent type `pf-git`, one `pf-base` pull request, and lists 7 product and 12 technical gate questions. Next: the product and technical gates, then the owner's approval.
- 2026-12-18: the product, technical and security reviews of the recommendation returned (see its "Gate results"): product and technical APPROVED WITH CONDITIONS, security FINDINGS (3 High, 6 Medium, 6 Low). `contract.md` section 11 records the amendments. Effort re-estimated to 1 to 1.5 days. Approved remains pending: the owner records it after the conditions are written into the brief (criteria 6 and 9, the main-thread statement, squash-at-merge check, Queue rank check). The `.claude/hooks` shadowing gap (High 2) predates this item and is to be registered separately on the owner's order.
- 2026-12-18: the brief was frozen with the gate conditions applied: criterion 6 reworded, criteria 10 to 13 added (orchestrator verification, what the separation does not cover, probe rules, the scope-check text), effort and the squash and rank checks recorded. The `.claude/hooks` shadowing gap (security High 2) was fixed directly in `pf-base` by the owner's order, without a new improvement or Issue (hook run with `python3 -I`; every adapter and every module next to the hooks is now a guard file). Next: the owner's approval, then slices 3 and 4.
- 2026-12-19: the owner approved the item ("Apruebo"). Still open before slice 3 starts: the name `pf-git` (working name), the probe repository for the draft pull request, the permission mode for publishing, accepting the inherited-environment residual, and the owner's cleanup of `settings.local.json`. Slice 3b guard-file edits are applied by the owner or by the main session after the owner opens the guard for that slice.
- 2026-12-19: slice 3 implemented in `pf-base` pull request #129 (non-guard files by `pf-coder`; guard files by the main session at the owner's order). Reviews: `pf-reviewer` APPROVE WITH COMMENTS; `pf-security-reviewer` twice (first review: 3 High, 4 Medium, several Low, all fixed; second review: no High, one Medium and Low items fixed). Notable finding older than this item: `shlex` read a `#` inside a word as a comment, so every hook tokenized `ls a#; rm -rf x` as `ls a`; fixed in all tokenizers with tests. Decisions recorded: the agent is `pf-git`; the probe repository for the draft pull request is `pf-improvements`; publishing moves outside auto mode if probe a shows the classifier answers the `ask` (withdrawn by the owner later on 2026-12-19, see the last entry); the inherited-environment residual is accepted. Accepted trade-off (reviewer Medium 1): the shared `pf-coder` role no longer carries git text, so Code Puppy has no publishing path until it has hooks (follow-up owner `pf-base`). Side effect: `pf-coder` can no longer edit any test under `.claude/hooks`. Next: merge, restart the session, then the live probes of slice 4 (criteria 1, 2, 3, 6, 12) on the owner's explicit command, with the draft pull request in `pf-improvements` closed by the owner.
- 2026-12-19: slice 4 run on the owner's explicit command after #129 merged and the session restarted; draft pull request #153 closed by the owner without merging; the `ask` answer is unresolved; Code Puppy git limits stay text-only (follow-up `pf-base`, owner).
- 2026-12-19: technical acceptance by pf-tech-lead: ACCEPTED WITH CONDITIONS. Conditions: stale wording updated; the auto-mode policy written into the pf-base roles and hardening-status; the owner accepts the criterion 6 shortfall (auto mode unproven) and the criterion 9 deviation (the Code Puppy `pf-coder` adapter lost its git rules, replaced by the stricter shared "no git writes" text); owners for three follow-ups. The owner accepted the criterion 6 shortfall and the criterion 9 deviation and owned all three follow-ups (auto-mode ask re-probe, organization rulesets, `gh run list`) on 2026-12-19, and accepted slice 5. Product acceptance is pending (pf-product-owner); the Project status change to Released is the owner's decision.
- 2026-12-19: Product acceptance (pf-product-owner): ACCEPTED WITH CONDITIONS. The criterion 6 shortfall (the `ask` probed only outside auto mode; policy: publish only outside auto mode) and the criterion 9 deviation (the Code Puppy `pf-coder` adapter lost its git rules; the shared 'no git writes' text is stricter) are accepted by the owner. The follow-ups (auto-mode `ask` re-probe, organization rulesets, `gh run list` pre-push check, fine-grained token, Code Puppy enforcement) are owned. Open conditions: the coordination Issue lists the follow-ups with a trigger (until the auto-mode re-probe is done, publish outside auto mode only (withdrawn by the owner later on 2026-12-19, see the last entry)), and the first real `pf-git` publish in a later item is checked for the orchestrator's verification (git status, log, show --stat; PR repository, head, base, draft state). Slice 5 closes when the Issue is updated and the owner sets the Project status.
- 2026-12-19: plan checkboxes for slices 3 and 4 and the validation checklist ticked after verification, except the hook-tests item, which stays open until the reverted-tree run (the `ask` probe also remains open).
- 2026-12-19: the hook suite ran on the reverted tree (the first parent of the #129 merge, `8f720ff`): 1086 passed. The hook-tests validation check is ticked; slice 5 remains open (the `ask` probe was done later the same day).
- 2026-12-19: the ask probe was repeated outside auto mode: the prompt appears, the owner confirmed three prompts (commit, push, `gh pr create`) and denied them, and none ran. Auto-mode behavior stays unresolved (the classifier is the likely answerer, not proven), so publishing stays outside auto mode (withdrawn by the owner later on 2026-12-19, see the last entry). Only slice 5 remains open; the "not verified" wording in `contract.md` and `docs/agents/hardening-status.md` is updated there.
- 2026-12-19: owner decision: `pf-git` also works in auto mode. The policy "publish only outside auto mode" (and "the brief states it, quoted from the owner") is withdrawn. In auto mode the classifier may answer the `ask` (likely, not proven), so the human confirmation is not guaranteed there; the owner accepts this residual. The remaining controls are the owner's quoted command, the hook's command and branch checks, branch protection and the reviewers. The follow-up to probe the `ask` inside auto mode stays with the owner. The acceptance verdicts above stay as recorded.
- 2026-12-20: slice 5 closed by the owner's order: the coordination Issue (pf-base #115) already carried the close-out, and the Project status was set to Released. Organization rulesets follow-up done with read-only `gh api`: the organization endpoint answers 403 (requires GitHub Team), so none exist; the 11 PF repositories have 0 repository rulesets and classic `main` protection with administrators enforced, required pull request, 2 to 4 required checks, and force-push and deletion blocked. Still open then: the auto-mode `ask` re-probe (closed in the next entry), the pre-push `gh run list` form, the fine-grained token, Code Puppy enforcement.
- 2026-12-20: Auto-mode re-probe (2026-12-20, draft pull request pf-improvements #161, closed without merging, remote branch deleted; the first auto-mode publish, #160, was not remembered by the owner, so it is no contrast): pf-git ran `switch -c`, `add`, `commit`, `push -u` and `gh pr create --draft` and saw no prompt; `gh pr create` failed once on a TLS timeout and was retried once. The owner watched the terminal and reported three prompts, each approved; which steps prompted was not recorded, and the hook `ask` and the `settings.json` `ask` were not distinguished (three prompts fit push plus both `gh pr create` attempts, or commit, push and one PR attempt). Result: in auto mode a prompt can reach the human; the classifier answering the `ask` was not observed. The controls stay the quoted command, the hook checks, branch protection and the reviewers.
- 2026-12-20: the remaining follow-ups were settled by the owner's order: `gh run list` implemented as a read-only form for `pf-git` (pf-base #133, open and awaiting the owner's merge; hook suite 1184 passed; the security review found `workflowName` and `headBranch` a prompt-injection channel, so they are not returned); Code Puppy enforcement registered as `IMP-059` (Issue pf-base #134); the fine-grained token is closed as an accepted residual. `IMP-054` has no open follow-up of its own once #133 is merged.
