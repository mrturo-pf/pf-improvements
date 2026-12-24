# Brief: the `pf-agt-git` guard rejects a pull-request number in `item-add`

Date: 2026-12-24

Status: draft; proposed by the owner (conversation, 2026-12-24: "Abre un seguimiento para el guard"); Issue [#162](https://github.com/mrturo-pf/pf-base/issues/162); intake gates pending; not started

Level: L (changes a security control, the `pf-agt-git` guard, and updates the `IMP-054` contract and `hardening-status.md`; same level as `IMP-065`)

Type: security

Scope: `IMP-065` criterion 13 showed that `gh project item-add 1 --owner mrturo-pf --url https://github.com/mrturo-pf/pf-base/issues/<N>` is accepted when `N` is a pull-request number: GitHub resolves the `/issues/N` URL to the pull request and creates a `PullRequest` item (probe of 2026-12-24: item with no rank, deleted by hand because no delete form is allowed). Make the guard refuse that case, or state why it cannot, with contract tests written first.

Related artifacts: `records/IMP-065-pf-git-project-intake` (plan, Live probe section), `docs/agents/hardening-status.md` item 13 in `pf-base`, `.claude/hooks/git_guard.py` (`gh_project_problem`).

Open question for the design (not decided here): the guard is stateless and offline, so it cannot look up whether `N` is an Issue. Options: (a) a read-only lookup by the guard with a fixed `gh issue view` form (adds a network call to a hook); (b) the main session checks the target before briefing `pf-agt-git`, recorded as a rule in the orchestrator role (no code, a stated limit); (c) accept the limit. The brief's first task is to choose, with `pf-agt-tech-lead`.

Until this ships: the main session reads the target and confirms it is an Issue before briefing `pf-agt-git` for `item-add`.

Product-review: pending

Tech-review: pending

Approved: pending

Acceptance criteria:

1. The chosen option is recorded with its reason, cost (none expected) and the residual it leaves.
2. If option (a), a contract test fails first for a pull-request number and passes after; existing `IMP-065` tests stay green; the hook suite passes on the new and the reverted tree.
3. `docs/agents/hardening-status.md` item 13 and the `IMP-054` contract are updated in the same change.
