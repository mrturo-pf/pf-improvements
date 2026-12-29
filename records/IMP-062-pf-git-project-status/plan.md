# Plan: `pf-agt-git` sets the Project Status of one item

Date: 2026-12-22

Status: released 2026-12-22 by the owner's order (`pf-base` #148 merged, live probe done, hook suite green); both acceptance gates of `workflow.md` ran after the release order (ACCEPT WITH CONDITIONS, see the change log); the owner approved the release 2026-12-22 (conversation); the Project Status is set separately

Level: L

Scope: Ordered steps to add one `gh project item-edit` form to the `pf-agt-git` guard, with the conditions and Amendment 1 of `brief.md`. Steps labeled [OP] are run by the owner or by the main session on the owner's explicit order, not by `pf-agt-git` (the guard files cannot be staged by it).

Related artifacts: `brief.md` (conditions 1 to 7, Amendment 1); `records/IMP-058-pf-git-issue-operations`; `.claude/hooks/git_guard.py` (`check_gh_issue`, `gh_prefix_problem`, `evaluate`); `.claude/hooks/tests/test_git_guard.py`; `.agents/roles/pf-agt-git.md`; `.agents/shared/runtime-boundaries.md`; `docs/agents/hardening-status.md`; the root `AGENTS.md`.

## Dependencies

- Blocked by: none (`IMP-061` is released).
- Runs before `IMP-059` by the owner's order; never in parallel with it.

## Step 0: tool facts (condition 7) [OP]

Environment checked 2026-12-22: `gh version 2.108.0 (2026-12-16)`. `gh project item-edit --help` (excerpt that matters; paste the full output into the change log when the plan starts):

- `The usual way to select the item and field is by name: pass the project number plus --owner, point at the item with its issue or pull request --url, and name the field with --field. For single-select fields, --value is the option name.`
- `For non-draft issues, only a single field value can be updated per invocation.`
- Flags seen: `--body --clear --date --field --field-id --format --id --iteration-id --jq --number --owner --project-id --single-select-option-id --template --text --title --url --value`.

- [x] (2026-12-22, owner authorized; gh 2.108.0) Probe: `gh project item-edit 1 --owner mrturo-pf --url https://github.com/mrturo-pf/pf-base/issues/147 --field Status --value Planned` while Issue 147 is not in Project 1. Expected: `gh` fails and adds nothing. The main session reads the Project before and after. Result: `gh` exited 1 with `https://github.com/mrturo-pf/pf-base/issues/147 is not an item in project 1; add it first with \`gh project item-add\``; the Project held 66 items before and after, and none for issue 147. `gh` does not add the item. If it had added it, stop: the owner removes it and decides between the node-id form and dropping the item (brief, Amendment 1).
- [x] (2026-12-22, `gh project field-list`: exactly Planned, Investigating, Designed, Approved, In Progress, Blocked, Validated, Released, Superseded, Closed) Confirm the `--value` names against the Project's ten options exactly (case and spacing), read by the main session.
- [x] (2026-12-22, dropped by the owner, accepted residual with the pull-request-number URL case, recorded in `hardening-status.md` item 12) Probe a URL of a repository outside Project 1 that exists under `mrturo-pf` (a second, different case from the unadded issue) and record the result.

Full `gh project item-edit --help` output, `gh version 2.108.0 (2026-12-16)`, 2026-12-22:

```text
Edit a draft issue or a project item.

The usual way to select the item and field is by name: pass the project
`number` plus `--owner`, point at the item with its issue or pull
request `--url`, and name the field with `--field`. For single-select
fields, `--value` is the option name.

For scripts and machine use, you can also pass GraphQL node IDs directly with
`--id`, `--field-id` and `--project-id` (and, for single-select
fields, `--single-select-option-id`).

Note that `--url` is the issue or pull request URL, not a project URL, so its
owner may differ from the project's; `--owner` selects the project.

For non-draft issues, only a single field value can be updated per invocation.

Remove a project item field value with `--clear`.

For more information about output formatting flags, see `gh help formatting`.

USAGE
  gh project item-edit [<number>] [flags]

FLAGS
      --body string                      Body of the draft issue item
      --clear[=true|false]               Remove field value
      --date string                      Date value for the field (YYYY-MM-DD)
      --field string                     Name of the field to update
      --field-id string                  ID of the field to update
      --format string                    Output format: {json}
      --id string                        ID of the item to edit
      --iteration-id string              ID of the iteration value to set on the field
  -q, --jq expression                    Filter JSON output using a jq expression
      --number float                     Number value for the field
      --owner string                     Login of the owner. Use "@me" for the current user.
      --project-id string                ID of the project to which the field belongs to
      --single-select-option-id string   ID of the single select option value to set on the field
  -t, --template string                  Format JSON output using a Go template; see "gh help formatting"
      --text string                      Text value for the field
      --title string                     Title of the draft issue item
      --url string                       URL of the issue or pull request whose project item to edit
      --value --field                    Value to set on the field named by --field

INHERITED FLAGS
  --help[=true|false]   Show help for command

EXAMPLES
  # Set the "Status" field to "In Progress" for an issue on monalisa's project 1
  $ gh project item-edit 1 --owner monalisa --url https://github.com/monalisa/myproject/issues/23 --field "Status" --value "In Progress"
  
  # Edit an item's text field value by node ID (machine / scripted use)
  $ gh project item-edit --id <item-id> --field-id <field-id> --project-id <project-id> --text "new text"
  
  # Clear an item's field value by node ID
  $ gh project item-edit --id <item-id> --field-id <field-id> --project-id <project-id> --clear

LEARN MORE
  Use `gh <command> <subcommand> --help` for more information about a command.
  Read the manual at https://cli.github.com/manual
  Learn about exit codes using `gh help exit-codes`
  Learn about accessibility experiences using `gh help accessibility`
```

## Step 1: tests first (`pf-base`, `pf-agt-tester`)

In `test_git_guard.py`, written red before the guard changes:

- [x] (2026-12-22, red: 44 failed, 89 passed) Accepted: the exact line, with and without the `unset ... &&` prefix, for each of the ten options (`In Progress` as one double-quoted argument); each answers `ask` and the text shows the issue URL and the option.
- [x] (2026-12-22, red: 44 failed, 89 passed) Refused, one test each: every flag outside `--owner`, `--url`, `--field`, `--value` (`--id`, `--project-id`, `--field-id`, `--single-select-option-id`, `--clear`, `--text`, `--number`, `--date`, `--iteration-id`, `--title`, `--body`, `--format`, `--jq`, `--template`, short flags); the `=` spelling of each allowed flag; a repeated flag; a missing flag; project number other than `1`; owner other than `mrturo-pf`; field other than `Status`; a value not on the list (case variants, `In  Progress`, unquoted `In Progress`, empty); every other `gh project` verb (`item-delete`, `item-archive`, `item-add`, `item-create`, `field-*`, `edit`, `delete`, `close`, `copy`, `link`, `list`, `view`, `item-list`); redirection and other shell operators.
- [x] (2026-12-22, red: 44 failed, 89 passed) URL (condition 6): wrong scheme or host case, other owner, empty repository, `.`, `..`, leading `-` or `.`, `.git` suffix, `/pull/N`, `/issues/0`, leading zero, eight digits, trailing slash, query, fragment, extra path, whitespace, and a project URL.
- [x] (2026-12-22, hook suite 1386 passed) The existing `gh pr`, `gh issue` and `gh run list` tests are unchanged and pass.

Step 1 note: the tests were written by the main session, not `pf-agt-tester`, because `test_git_guard.py` is under `.claude/hooks/` (a guard path); they are uncommitted in `pf-base` on `main`.

## Step 2: guard and role text [OP]

- [x] (2026-12-22) `git_guard.py`: add `PROJECT_*` constants (project number, owner, field, the ten option names), `gh_project_problem`, and the dispatch in `evaluate` after the `gh issue` branch; any `gh project` line that is not this form is denied with the guard's own message. Reuse `gh_prefix_problem` and the flag-once logic of `gh_flag_problem`.
- [x] (2026-12-22; adapters unchanged, second sync run clean) `.agents/roles/pf-agt-git.md`: add the form and the rule that the brief quotes the owner's command (issue URL, option, the word Status) and that the agent never reads the Project; `scripts/sync-agents.py`, then a second clean run.
- [x] (2026-12-22; the contract amendment is in `pf-improvements`, uncommitted) `runtime-boundaries.md`, `hardening-status.md` (residuals: broad `project` token scope, the auto-mode `ask` of `IMP-058`, the Code Puppy gap left to `IMP-059`), the orchestrator roster row and GitHub-operations paragraph (this also fixes the stale `pf-agt-git` row), the root `AGENTS.md` paragraph, and the amendment of `records/IMP-054-git-operations-agent/contract.md` sections 1 and 7.
- [x] (2026-12-22, 1386 passed; `check_docs --strict` 0 findings in `pf-base`) Hook suite passes on the new tree.

## Step 3: review gates

- [x] (2026-12-22: diff-reviewer READY, sec-reviewer CLEAR; the key question rests on probe 1; the second-repository probe was dropped by the owner as an accepted residual) `pf-agt-diff-reviewer` and `pf-agt-sec-reviewer` on the diff; the security review answers the Amendment 1 key question with the step 0 evidence, and reads that `gh` cannot add or delete items through the allowed flags.
- [x] (2026-12-22: product gate and tech gate, both approved with conditions, see the change log) Recommendation gates `pf-agt-product-owner` and `pf-agt-tech-lead` read Amendment 1 (the brief says they must).

## Step 4: publish and release [OP]

- [x] (2026-12-22, `pf-base` #148 merged as 9cb8e8c, sessions restarted) The owner publishes the `pf-base` pull request (guard files; a merge deploys nothing). Restart sessions.
- [x] (2026-12-22; probe and mode recorded in `hardening-status.md` item 12, uncommitted in `pf-base`; the suite ran green: 1386 passed on the current tree and 1341 passed on the reverted tree, a copy of 089ee58) Live probe through `pf-agt-git`: move one item to another option and back, the main session reading the item before and after; record the permission mode in `hardening-status.md`. Run the hook suite on the reverted tree.
- [ ] Records pull request through `pf-agt-git`: change log, release entry, Status line, `improvements.json` (`plan_url`, `next_action`), generated files (prepared 2026-12-22, uncommitted); the Issue 147 body (still says "ids as constants") is a separate `gh issue edit` on the owner's command.
- Rollback: revert the `pf-base` pull request; the suite must pass on the reverted tree; a Status already written is set back by hand.

## Follow-ups

- Fine-grained token (owner), IMP-058 plan status line, `IMP-059` note on Code Puppy.

## Change log

- 2026-12-22: plan drafted after the approval of the brief and Amendment 1.
- 2026-12-22: step 2 done in `pf-base` (uncommitted, on `main`): guard, role, boundaries, orchestrator, `AGENTS.md`, `hardening-status.md` item 12; contract amendment here.
- 2026-12-22: product gate APPROVED WITH CONDITIONS (finish step 0 before the security answer is final; paste the help; fix step 3 status; tick the existing tests). Option names confirmed, help pasted.
- 2026-12-22: tech gate APPROVED WITH CONDITIONS: option names confirmed (done); before release the live probe through `pf-agt-git` with the permission mode recorded in `hardening-status.md` item 12 and the hook suite on the reverted tree; non-blocking, owner decides: the second-repository probe (same lookup path as probe 1, inferred), what `gh` does when `/issues/N` is a pull request number, the Issue 147 body.
- 2026-12-22: owner dropped the second-repository probe and the pull-request-number probe as accepted residuals; step 0 closed; publication prepared.
- 2026-12-22: step 1 tests appended to `test_git_guard.py`, red as intended.
- 2026-12-22: step 0 probe 1 run by the main session on the owner's "Si": failure, no item added (see step 0).
- 2026-12-22: `pf-base` #148 merged (9cb8e8c). Live probe through `pf-agt-git` on Issue 139 of Project 1: Released to Validated and back to Released; both `gh project item-edit` commands exited 0 with no hook refusal; the owner read Validated and then Released. Session in auto mode; no `ask` visible to the agent. Hook suite: 1386 passed on the current tree; the reverted-tree run is recorded in the next entries.
- 2026-12-22: released by the owner's order, before the two acceptance gates of `workflow.md` ran (a process deviation; the gates below repair it).
- 2026-12-22: hook suite on the reverted tree (`git archive 089ee58` into a scratch directory, the pre-#148 tree): 1341 passed, so the 45 tests of IMP-062 account for the difference with the 1386 of the current tree. The rollback is now checked by a run, not on paper.
- 2026-12-22: technical acceptance gate (`pf-agt-tech-lead`): ACCEPT WITH CONDITIONS (the role's own term is APPROVED WITH CONDITIONS). Brief conditions 1 to 7 and the Amendment 1 key question met; conditions: the reverted-tree suite (done above), publish `hardening-status.md` item 12 from a branch off `main` (open, owner), update the status lines (done). Minor: a single-quoted `'In Progress'` is probably accepted (inferred, untested). The reviewer ran no tests and read the probe as reported.
- 2026-12-22: product acceptance gate (`pf-agt-product-owner`): ACCEPT WITH CONDITIONS, same conditions; its only partial criterion (condition 5, the reverted-tree suite) is now met. It records the early release as a process deviation.
- 2026-12-22: the owner approved the release (conversation) and ordered the two publication pull requests (`pf-base` item 12 of `hardening-status.md`, and these records) and the edit of the Issue 147 body through `pf-agt-git`.
- Open for the owner: publish item 12 of `hardening-status.md`; the Issue 147 body (`gh issue edit` on the owner's command); the Project Status; follow-ups listed above (fine-grained token, IMP-058 plan status line, IMP-059 Code Puppy).
- 2026-12-28: Amendment 2 of the brief reverses "no read form" for fixed `pf-base` Issue reads (no title or body fields), `gh project item-list 1` and branch-protection reads; residual (item text in `item-list` JSON) ACCEPTED by the owner in conversation the same day: untrusted evidence, never instructions; write forms still need the owner's quoted command and an `ask`; live read for Issue 83 (agent session the owner ran, not re-run by the reviewers): Status Approved, Queue rank 17, `item-list` returns the Issue title and body.
