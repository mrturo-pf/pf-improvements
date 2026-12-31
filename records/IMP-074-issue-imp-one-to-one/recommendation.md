# Recommendation: one Issue for each IMP, enforced by the validator

Date: 2026-12-31

Level: M (one repository, `pf-improvements`. No `.github`, `.agents` or `pf-base` change is needed; see 2.6.)

Related artifacts: `brief.md` (v3, criteria 1 to 8), `plan.md` (steps 3 to 8 carry this out).

Owner decisions of 2026-12-31 on the open questions (section 10): Q1 yes, Q2 report-only, Q3 yes to both extra checks, Q4 skip `backlog/README.md`, Q5 goes into IMP-073 and stays outside this item.

Product gate 2026-12-31: approved with conditions (pf-agt-product-owner); conditions applied in this text; verdict recorded 2026-12-31 (pf-agt-recorder).

Technical gate 2026-12-31: approved with conditions (pf-agt-tech-lead); conditions applied in this text; verdict recorded 2026-12-31 (pf-agt-recorder).

Product-review: approved with conditions (pf-agt-product-owner, 2026-12-31, round 1; five conditions applied)

Tech-review: approved with conditions (pf-agt-tech-lead, 2026-12-31, round 1; six conditions applied, residual L4 accepted)

Approved: 2026-12-31 by the owner (recommendation of 2026-12-31, Level M; the Q1 to Q4 decisions and the two gates applied)

Superseded-by: none

## 1. Executive summary

- **Validator: three new manifest checks.** In `scripts/validate-improvements.py`, replace the one-line `issue_url` check with three checks inside the existing `validate()` loop:
  - an `issue_url` may be null only for the closed constant `NULL_ISSUE_EXEMPT` (`IMP-012` to `IMP-016`);
  - every other value must be a string that passes `re.fullmatch` against the single `pf-base` Issue URL form;
  - no two entries may share a URL. A URL counts as seen only after it passes the pattern.
- **Validator: index and records check.** Add a function `check_index()` that compares `index.md` and the `records/` directory names with the manifest. `IMP-017` to `IMP-020` are a named exception list, `RECORDS_WITHOUT_ENTRY`.
- **Validator: inline self-check.** Add `self_check()`, which runs both functions on small inline manifests at the start of `main()` and returns 1 when an expectation fails.
- **No change to error handling or outputs.** Errors still accumulate. `main()` still returns 1 before writing anything. The manifest does not change, so `generated/` does not change.
- **Index rows.** Correct the `IMP-022` and `IMP-023` rows of `index.md` to show Issues 45 and 46.
- **Backlog view.** `backlog/build.py` gets a URL-only comparison between the Project export and the manifest. It prints "NOT checked" whenever the export was not refreshed or is truncated, and never prints OK in that case. It reports only; the exit code does not change.
- **Documents.** The rule text lives once in `README.md`. `workflow.md` links to it. `improvements/AGENTS.md` gets one line for the manual Project read.
- **Cost:** about one day of agent work (inferred, not measured). No infrastructure.

## 2. Facts verified by reading

Paths are relative to `improvements/` unless stated. The planner read these on 2026-12-31; the main session confirmed the counts, the index mismatches and the `gh` default limit by running a read-only script and `gh project item-list --help`.

### 2.1 Validator
- `scripts/validate-improvements.py`:
  - `TYPES` is at lines 15-31 and `https_url()` at 34-40.
  - `validate()` is at 43-91. It builds an `errors` list. Messages use `f"{prefix}.<field> ..."` with `prefix = f"improvements[{index}]"` (line 55), or `f"duplicate id: {item_id}"` (line 64).
  - The current `issue_url` check is lines 84-85: `https_url(item.get("issue_url"), nullable=True)`, message `"{prefix}.issue_url must be HTTPS or null"`. It allows null for every entry and does not look for duplicates.
  - The `nullable=True` call at line 84 is the only use of `nullable` in the file (inferred: a module with a hyphen in its file name cannot be imported normally, so no other caller is likely).
- `main()` (159-186) parses `--manifest` (default `improvements.json`, relative to the working directory) and `--write-generated`; it prints `error: ...` for each error and returns 1 (167-170) before any write (173-185).
- `generate_context()` prints `pending coordination issue` for a null `issue_url` (line 120). That stays, because the exempt entries keep null.

### 2.2 Manifest
`improvements.json` has 83 entries: 68 `IMP-*` and 15 `HIST-*` (confirmed by script).
- 5 have a null `issue_url`: `IMP-012` to `IMP-016`. The other 78 are non-null.
- The brief's counts (82, 67 and 77) were taken before the `IMP-074` entry was added.
- Every non-null URL has the form `https://github.com/mrturo-pf/pf-base/issues/<n>` with no leading zero, and there is no duplicate (confirmed by script).
- `IMP-022` has `issues/45` and `IMP-023` has `issues/46`.

### 2.3 Index and records
- `index.md` has a table header at lines 10-11, then 87 data rows (lines 12-98): 83 manifest IDs plus the 4 exceptions `IMP-017` to `IMP-020`.
- Each row has four cells: the ID in backticks, the slug in backticks, the Issue cell, and the artifact link.
- The Issue cell is either `[Issue](<url>)` or the literal `Issue pending intake`.
- The rows for `IMP-012` to `IMP-016` and `IMP-017` to `IMP-020` say pending.
- The rows for `IMP-022` (line 48) and `IMP-023` (line 49) say "Issue pending intake", which contradicts the manifest. These are the only mismatches (confirmed by script).
- `records/` holds only directories named `<ID>-<slug>`. `IMP-017` to `IMP-020` are the only directories without a manifest entry (checked with ls).

### 2.4 Backlog view
`backlog/build.py`:
- `refresh()` (43-67) runs `gh project item-list 1 --owner mrturo-pf --format json --limit 200`. It returns nothing. On failure it prints `refresh: failed, using existing export` (line 67).
- `--offline` skips the refresh (72-73).
- `all_items` (line 77) holds every item. `items` (line 85) drops the `Closed`, `Superseded` and `Released` statuses, so the comparison must use `all_items`.
- The script can stop early through `die()` on missing `es.json` texts (89-91).
- `backlog/README.md:80-81` documents that items past 200 are silently missing.

### 2.5 Project export (local copy only, possibly stale)
`backlog/project-export.json` is git-ignored. The local copy predates adding Issue 189 to the Project (it has 78 items and contains `issues/185` and `issues/188` but not `issues/189`). Issue titles in it are untrusted text. **Not verified:** the live Project state through this file.

### 2.6 CI
`.github/workflows/improvement-validation.yml`:
- The `pull_request` trigger has no path filter, so every pull request runs `python3 scripts/validate-improvements.py --write-generated` and then `git diff --exit-code -- generated` from the checkout root. A pull request that changes only `index.md` or `backlog/` still runs the new checks. No `.github` change is needed, so the item stays Level M.
- The `push` path filter does not include `index.md`. After a merge that changes only `index.md`, the push run is skipped. The pull request run already covered it (accepted, no change).

### 2.7 Issue template
`.github/ISSUE_TEMPLATE/improvement.md:4` has `title: "IMP-XXX — "`. This template lives in `pf-improvements`, while Issues are created in `pf-base`. Whether `pf-base` offers the same template is not verified.

### 2.8 Project read through pf-agt-git
- `pf-base/.agents/roles/pf-agt-git.md` and `pf-base/.claude/hooks/git_guard.py` allow `gh project item-list 1 --owner mrturo-pf --format json [--limit 1-200]`.
- `gh project item-list` fetches 30 items by default (confirmed in its help). The Project has 79 items. Without `--limit 200` the manual read would be truncated and report false "missing from the Project" findings. This recommendation therefore uses `--limit 200` (owner decision Q1; it is the only change to the brief's literal text of criterion 8b).

### 2.9 Out-of-scope finding
`improvements.json` line 440: the `IMP-013` `plan_url` points to `records/IMP-013-pf-svc-reference-to-reference/plan.md`, but the directory is `records/IMP-013-pf-rates-to-reference/` (confirmed). `https_url()` checks only the scheme and the host. Fixing it changes the manifest and so `generated/`, which this brief forbids. See Q5.

## 3. The manifest checks (criteria 1 to 4)

New module constants, next to `TYPES`:

```python
# Closed list: historical entries without an Issue; changed only by an owner decision.
NULL_ISSUE_EXEMPT = frozenset({"IMP-012", "IMP-013", "IMP-014", "IMP-015", "IMP-016"})
ISSUE_URL_RE = re.compile(r"https://github\.com/mrturo-pf/pf-base/issues/[1-9][0-9]*")
```

In `validate()`, add `seen_issue_urls: dict[str, Any] = {}` next to `seen_slugs` (line 52). Replace lines 84-85, at the same position in the per-item loop, with:

```python
        issue_url = item.get("issue_url")
        if issue_url is None:
            if not (isinstance(item_id, str) and item_id in NULL_ISSUE_EXEMPT):
                errors.append(f"{prefix}.issue_url must not be null; only IMP-012 to IMP-016 are exempt")
        elif not isinstance(issue_url, str) or not ISSUE_URL_RE.fullmatch(issue_url):
            errors.append(f"{prefix}.issue_url must match https://github.com/mrturo-pf/pf-base/issues/<n>")
        elif issue_url in seen_issue_urls:
            errors.append(f"duplicate issue_url: {issue_url} ({seen_issue_urls[issue_url]} and {item_id})")
        else:
            seen_issue_urls[issue_url] = item_id
```

How this meets the criteria:
- **Order:** null check, then the string type check together with `fullmatch`, then the duplicate check. A URL is recorded as seen only in the last branch, after it has passed the pattern.
- **Pattern:** `fullmatch` is used, not `match` with `$`, so a trailing newline is rejected. `[0-9]` is used, not `\d`, so non-ASCII digits are rejected. The match is case-sensitive, so an uppercase host fails.
- **Exemption:** it applies only to the null branch. An exempt entry with a malformed URL still fails. The exemption test is `not (isinstance(item_id, str) and item_id in NULL_ISSUE_EXEMPT)`, so an unhashable `id` (for example a list) is not looked up in the frozenset and produces an error, not a `TypeError` traceback.
- **Scope:** `HIST-*` entries go through all three branches (criteria 1 and 2).
- **Behavior of `main()`:** errors append to the same list and accumulate (criterion 4). `main()` is unchanged in this respect: it prints all errors and returns 1 before any write.
- **Cleanup:** remove the now-unused `nullable` parameter from `https_url()`. `project_url` and `plan_url` keep their calls.
- **Removed message:** the old message `issue_url must be HTTPS or null` disappears. A search found no consumer of that text outside the script (`scripts/`, `README.md`, `workflow.md`, `AGENTS.md`, `backlog/build.py`, `automation/`).

## 4. Inline self-check (criterion 6)

### 4.1 Helpers and cases
These are private helpers in the script. They hold no real data:

```python
def _entry(item_id, issue_url):
    return {"id": item_id, "slug": item_id.lower(), "level": "S", "type": None, "owner": "pf-base",
            "affected": ["pf-base"], "project_url": "https://github.com/orgs/mrturo-pf/projects/1",
            "issue_url": issue_url, "plan_url": "https://github.com/mrturo-pf/pf-improvements/blob/main/plan.md",
            "next_action": "none"}

def _manifest(*entries):
    return {"schema_version": 1, "improvements": list(entries)}

U = "https://github.com/mrturo-pf/pf-base/issues/"
```

The base entry must itself pass every other `validate()` rule (the coder adjusts the field values, for example `type`, to the real rules, and the "valid" case proves it).

Each case is `(name, manifest, index_text or None, record_names or None, expected)`:
- `expected` is `None` for a case that must pass (no errors).
- Otherwise it is a substring that must appear in exactly one error, with no other error. Requiring exactly one error stops a broken base entry from hiding a case.
- A case with `index_text=None` runs only `validate()`. Otherwise it runs `validate() + check_index()`.

| Name | Manifest | Expected |
| --- | --- | --- |
| valid | `IMP-901` `U+"1"`, `HIST-901` `U+"2"` | pass |
| duplicate across HIST and IMP | `HIST-901` `U+"7"`, `IMP-901` `U+"7"` | `duplicate issue_url` |
| null on non-exempt IMP | `IMP-901` `None` | `must not be null` |
| null on HIST | `HIST-901` `None` | `must not be null` |
| null on exempt passes | `IMP-012` `None` | pass |
| exempt with bad URL fails | `IMP-012` `U+"7/"` | `must match` |
| trailing slash | `U+"7/"` | `must match` |
| trailing newline | `U+"7\n"` | `must match` |
| http | `"http://github.com/mrturo-pf/pf-base/issues/7"` | `must match` |
| uppercase | `"https://GitHub.com/mrturo-pf/pf-base/issues/7"` | `must match` |
| query string | `U+"7?x=1"` | `must match` |
| fragment | `U+"7#c"` | `must match` |
| leading zero | `U+"07"` | `must match` |
| other repository | `"https://github.com/mrturo-pf/pf-improvements/issues/7"` | `must match` |
| non-string | `7` (an int) | `must match` |
| bad URL is not counted as seen | `IMP-901` `U+"7/"`, `IMP-902` `U+"7/"` | two `must match` errors and no `duplicate` error; this case alone is checked as "exactly these two messages" |

The index cases from section 5.4 belong to the same list.

### 4.2 Invocation
```python
def self_check() -> list[str]:  # returns one failure line per wrong expectation
    ...

def main() -> int:
    parser = ...
    args = parser.parse_args()
    failures = self_check()
    if failures:
        for failure in failures:
            print(f"self-check failed: {failure}")
        return 1
    ...
```

- The self-check runs right after `parse_args()`, so `--help` still works, and before the manifest is read.
- Each failure line names the case and lists the errors actually produced.
- It runs in the existing CI step, so no `.github` change is needed.

### 4.3 Proof that a wrong expectation fails
`pf-agt-coder` temporarily changes the expectation of "null on exempt passes" to `"must not be null"`.
1. Run `python3 scripts/validate-improvements.py`. It must exit 1 and print `self-check failed: null on exempt passes: ...`.
2. Revert the change.
3. Record the command, the exit code and the printed line in the plan change log.

## 5. index.md and records cross-check (criterion 7)

### 5.1 Signature and inputs
```python
# Records with an index row but no manifest entry; registering them is a separate owner decision.
RECORDS_WITHOUT_ENTRY = frozenset({"IMP-017", "IMP-018", "IMP-019", "IMP-020"})

def check_index(manifest, index_text: str, record_names: list[str]) -> list[str]:
```

- `main()` reads `Path("index.md")` and the directory names under `Path("records")`. Both are relative to the working directory, like the manifest default and `generated/`.
- An `OSError` becomes the error `cannot read index.md: <reason>` or `cannot read records: <reason>`, not a traceback.
- `main()` then uses `errors = validate(manifest) + check_index(manifest, index_text, record_names)`.
- `check_index` builds its map only from items that are dicts with a string `id`. A manifest that is already structurally broken therefore produces errors, not a crash.
- When `improvements` is not a list, `check_index` returns no errors of its own (`validate()` already reports it).

### 5.2 How index.md rows are parsed
1. After stripping surrounding whitespace, a line is a row candidate only if it starts with one pipe followed by a space and a backtick (the pipe, the space and the backtick), and it ends with exactly one pipe. That excludes the header, the separator and the prose. A candidate that does not meet both ends is `index.md line <n>: unrecognized row`.
2. Remove exactly one pipe from each end (not a repeated strip of the pipe character, and no slicing without first checking the last character), split the rest on the pipe character, and strip each cell.
3. The row must have exactly 4 cells, and cell 1 must fullmatch the ID in backticks (`IMP` or `HIST`, a dash and digits). Otherwise: `index.md line <n>: unrecognized row`. A candidate row whose ID cell is not recognized does not count as any ID's row.
4. Cell 3 must fullmatch `[Issue](<url>)` with a URL without spaces, which gives the URL, or equal `Issue pending intake`, which means null. Otherwise: `index.md line <n>: unrecognized Issue cell for <ID>`. A row whose ID cell is recognized counts as that ID's row even when its Issue cell is unrecognized, so the manifest entry does not also report `has no row`.
5. Slugs and URLs never contain a pipe. A stray pipe changes the cell count and fails closed: the row is `unrecognized row` and does not count as the ID's row, so the manifest entry also reports `index.md has no row for <ID>`.
6. A row mistyped so that it does not start with a pipe, a space and a backtick is skipped as prose. Its manifest entry then reports `index.md has no row for <ID>`, so the check still fails closed.
7. Residual L4 (technical, accepted by the owner 2026-12-31): a mistyped row for one of `IMP-017` to `IMP-020` is skipped silently as prose, because those IDs have no manifest entry to report it.

### 5.3 What is compared, and the messages
- An ID with more than one row: `index.md has more than one row for <ID>`.
- A manifest entry with no row: `index.md has no row for <ID>`.
- A row whose ID has no manifest entry and is not in `RECORDS_WITHOUT_ENTRY`: `index.md row <ID> has no manifest entry`.
- A row whose Issue cell differs from the manifest: `index.md row <ID> shows <shown> but the manifest has <expected>`. `<shown>` and `<expected>` are the URL, or `Issue pending intake` and `null`. Pending matches only null. A URL matches only the identical string.
- A `records/` entry is checked only if it is a directory. Its name must match the pattern of an ID followed by a dash. Otherwise: `records/<name> does not start with an IMP-XXX or HIST-XXX ID` (owner decision Q3b: yes).
- A directory whose ID has no manifest entry and is not in the exception list: `records/<name> has no manifest entry`.
- An exception ID that gains a manifest entry: `<ID> is in RECORDS_WITHOUT_ENTRY but has a manifest entry; remove it from the list` (owner decision Q3a: yes). This keeps the list closed and honest.
- Not checked, on purpose: that every manifest entry has a records directory, slug agreement, and the artifact links (`check_docs` covers links).

### 5.4 Self-check cases for the cross-check
These are added to the section 4 list. They use the "valid" manifest and the records `["IMP-901-a", "HIST-901-b"]`:

| Case | Expected |
| --- | --- |
| matching rows | pass |
| row says pending but the manifest has a URL (the `IMP-022` shape) | `shows Issue pending intake but the manifest has` |
| row URL differs | `shows https://` |
| missing row for `HIST-901` | `has no row for HIST-901` |
| duplicate row for `IMP-901` | `more than one row` |
| extra row and record for `IMP-017` | pass |
| extra row for `IMP-902` | `row IMP-902 has no manifest entry` |
| record `IMP-903-x` | `records/IMP-903-x has no manifest entry` |
| record `notes` | `does not start with` |
| manifest gains `IMP-017` with a URL, plus a matching row | `is in RECORDS_WITHOUT_ENTRY` |
| Issue cell `[Issue](<url>) extra` | exactly one error, `unrecognized Issue cell` (and no `has no row` error) |
| row with the wrong number of cells (a stray pipe) for `IMP-901` | exactly two errors, checked as exactly these two: `unrecognized row` and `has no row for IMP-901` |

### 5.5 Corrected rows
These replace `index.md` lines 48-49. The numbers match the manifest:

```
| `IMP-022` | `pf-cloud-infra` | [Issue](https://github.com/mrturo-pf/pf-base/issues/45) | [artifact](records/IMP-022-pf-cloud-infra/recommendation.md) |
| `IMP-023` | `github-repository-governance` | [Issue](https://github.com/mrturo-pf/pf-base/issues/46) | [artifact](records/IMP-023-github-repository-governance/recommendation.md) |
```

Expected result on the real repository after the fix: no errors (the main session already confirmed by script that these two rows are the only mismatches; the coder's run must show it again).

## 6. backlog/build.py comparison (criterion 8a)

### 6.1 Code changes
- `refresh()` returns `True` on success (after `os.replace`) and `False` in the `except` branch.
- At lines 72-73: `refreshed = "--offline" not in sys.argv[1:] and refresh()`.
- Right after `all_items = data["items"]` (line 77), before the `es.json` check that can stop the script, add a block that:
  - reads `improvements.json` from `ROOT`. `build.py` reads it without `die()`: on a read or parse error it prints `project-check: NOT checked (cannot read improvements.json: <reason>)` and still builds the page;
  - builds `manifest_urls` from the non-null `issue_url` values;
  - builds `project_urls` from `(i.get("content") or {}).get("url")` over `all_items`, so `Released` and `Closed` items are included. Draft items with no URL are skipped. Only an item whose URL fullmatches the `pf-base` Issue form `https://github.com/mrturo-pf/pf-base/issues/<n>` (the same pattern as `ISSUE_URL_RE`; `build.py` defines its own copy and does not import the validator) enters `project_urls`;
  - prints every other Project item that has a URL (a pull request, an Issue of another repository) on its own line, `project-check: Project item that is not a pf-base Issue (information only): <url>`, and never counts it as a mismatch. The output is self-evident: such a line changes neither the status line nor the two lists;
  - compares the counted URLs as plain strings. Titles, bodies and the "improvement ID" field are never used.

### 6.2 The two lists and the status lines
```
project-check: Project Issue with no manifest entry: <url>
project-check: manifest Issue missing from the Project: <url>
```

Status line, exactly one per run:
- When the export was refreshed, `data.get("totalCount") == len(all_items)`, and both lists are empty: `project-check: OK, <n> Project Issues and <m> manifest Issues match one to one`.
- When refreshed and complete, with differences: `project-check: MISMATCH (<a> Project-only, <b> manifest-only)`, followed by the lists.
- When not refreshed (refresh failed or `--offline`): `project-check: NOT checked (the export was not refreshed; differences below come from a possibly stale export and are for information only)`, followed by the lists.
- When `totalCount` is missing or differs from the item count: `project-check: NOT checked (the export holds <k> of <t> items)`, followed by the lists.

- When `improvements.json` cannot be read or parsed: `project-check: NOT checked (cannot read improvements.json: <reason>)`, and the page is still built.

OK is printed only on the first path. It is never printed after a failed refresh.

### 6.3 Exit behavior
The exit code is unchanged (0 when the page is built); owner decision Q2: report only. `build.py` is a local view tool for a git-ignored page. A stale export would make a failing exit code fire falsely, and the gate is the manual read in 6.4.

Expected output on the local export with `--offline` (inferred, it predates Issue 189 in the Project): NOT checked; Project-only `issues/185`; manifest-only `issues/189`. A refreshed run should show only 185 until `IMP-073` is registered. The refreshed result must be checked by the owner, because it needs `gh`.

### 6.4 Manual step (criterion 8b)
This text is used in the README rule and in the AGENTS.md line. It differs from the brief's literal text only by `--limit 200` (Q1):

> At registration and at closure, read Project 1 (`gh project item-list 1 --owner mrturo-pf --format json --limit 200`, through `pf-agt-git`) and confirm that every Issue in it has exactly one manifest entry and every manifest `issue_url` is in the Project; a failed read means not checked.

Unchecked residual: an Issue added to the Project without a manifest entry between two such reads.

## 7. Document text (criteria 5 and 8b)

### 7.1 README.md
Add a new subsection right after step 5 of "Registering a new improvement" (after line 137), so it gets the anchor `#one-issue-for-each-improvement`. This is the only place that holds the rule:

```markdown
#### One Issue for each improvement

Every improvement has exactly one Issue in `mrturo-pf/pf-base`, and every improvement
Issue has exactly one `IMP-XXX`. The Issue title starts with the ID by
convention, in the form `IMP-XXX — `; the validator cannot see titles. The
manifest `issue_url` of the entry points to that Issue in the form
`https://github.com/mrturo-pf/pf-base/issues/<n>`, and no two entries share an Issue.
`HIST-*` entries follow the same rule. Only `IMP-012` to `IMP-016` (historical, no
Issue) may keep a null `issue_url`; that list changes only by an owner decision.
Because the Issue is created before the manifest entry (steps 3 and 5), a new entry
never has a null `issue_url`.

`scripts/validate-improvements.py` enforces the URL form, the null rule, the absence of
duplicates, and the agreement of `index.md` and `records/` with the manifest
(`IMP-017` to `IMP-020` are a named exception until they are registered). It cannot
see GitHub. At registration and at closure, read Project 1
(`gh project item-list 1 --owner mrturo-pf --format json --limit 200`, through
`pf-agt-git`) and confirm that every Issue in it has exactly one manifest entry and
every manifest `issue_url` is in the Project; a failed read means not checked.
`python3 backlog/build.py` prints the same comparison from its export and says
"NOT checked" when the export was not refreshed.
```

### 7.2 workflow.md
Replace lines 120-121 with:

```markdown
- each improvement and its GitHub Issue correspond one to one, as the
  [README rule](README.md#one-issue-for-each-improvement) states; the Issue links to its
  canonical Git artifacts, and historical Issues preserve context without replacing evidence;
```

### 7.3 improvements/AGENTS.md
Add one bullet in "Keep the Project, the roadmap and the backlog view consistent", after the `build.py` bullet:

```markdown
- At registration and at closure, read Project 1 (`gh project item-list 1 --owner mrturo-pf --format json --limit 200`, through `pf-agt-git`) and confirm that every Issue in it has exactly one manifest entry and every manifest `issue_url` is in the Project; a failed read means not checked ([rule](README.md#one-issue-for-each-improvement)).
```

`backlog/README.md` is not changed (owner decision Q4).

## 8. Implementation steps, owners and evidence

Every step is done by `pf-agt-coder` and touches only the files named.

1. **Plan step 3.** `scripts/validate-improvements.py`: the constants, the three checks (section 3), removal of `nullable`, `self_check()` with the section 4 cases, and the `main()` invocation.
2. **Plan step 4.** `scripts/validate-improvements.py`: `check_index()`, the reads in `main()` and the section 5.4 cases. `index.md`: replace lines 48-49 (section 5.5). Do the index fix in the same change: without it, the real repository fails the new check.
3. **Plan step 5.** `backlog/build.py`: section 6.
4. **Plan step 6.** `README.md`, `workflow.md` and `improvements/AGENTS.md`: section 7.
5. **Plan step 7.** Evidence (below), recorded in the plan change log.
6. **Plan step 8.** `pf-agt-diff-reviewer`, then the owner publishes through `pf-agt-git`. The paths are `scripts/`, `backlog/`, `index.md`, `README.md`, `workflow.md` and `AGENTS.md`; none is a path `pf-agt-git` is barred from (`scripts/quality` is not involved, and `improvements/AGENTS.md` is not under `.agents/`). Use a `feat/` or `docs/` branch.

**Why there is no `pf-agt-tester` step.**
- The owner decided on 2026-12-30 that the tests are an inline self-check written by the coder, with no `.github` change.
- `pf-improvements` has no test runner or test folder in CI.
- The `tests/contract` and `tests/acceptance` rule applies to module repositories.
- Independence residual: the same agent writes the code and its checks. Mitigation: this recommendation fixes the case list in advance, and the diff reviewer confirms that every listed case exists with the stated expectation.

**Validation commands.** Run from `improvements/`, all local:

```bash
python3 scripts/validate-improvements.py --write-generated && git diff --exit-code -- generated
python3 scripts/validate-improvements.py
python3 scripts/check-language.py --all --mode markdown
python3 scripts/check-language.py --all --mode comments
python3 scripts/check-language.py --all --mode user-facing --report
python3 ../modules/pf-svc-common/scripts/check_docs.py --root . --strict
python3 backlog/build.py --offline
rg -n "exactly one Issue in" README.md workflow.md AGENTS.md
```

Expected results:
- The `check_docs` run resolves the new anchor.
- `build.py --offline` prints the NOT checked line and, on the current export, Issues 185 and 189.
- The final search returns exactly one hit, in `README.md`.

**Evidence to record in the plan:**
- **Project read before implementation:** before implementation starts, the plan change log records a live read of Project 1 confirming the item of Issue 189 at Queue rank 18 and that roadmap row 6a agrees (read through `pf-agt-git`; on 2026-12-31 the main session already read it: Issue 189 at rank 18, PR 274 merged).
- **Completeness at the acceptance gate:** at the acceptance gate the plan change log must hold every evidence item of this section. A missing refreshed `build.py` run is recorded as an unverified residual, never as passed.
- **Diff reviewer check:** the `pf-agt-diff-reviewer` must confirm that every case of the section 4.1 and 5.4 tables exists with its stated expectation (exactly one error, no extra) and that the strictness of `check_index` matches section 5.3 and adds nothing beyond it.
- **Real repository:** the real manifest and index pass and print the "Validated" line; the `generated/` diff is clean.
- **Broken manifest:**
  - Copy `improvements.json` to the scratch directory, outside the repository.
  - In the copy, set `IMP-021` to `.../issues/44/`, `IMP-024` to null, and `HIST-007` to `.../issues/12`, which duplicates `HIST-008`.
  - Run `python3 scripts/validate-improvements.py --manifest <scratch copy> --write-generated` from `improvements/`.
  - Expect exit 1 with one `must match`, one `must not be null`, one `duplicate issue_url`, and the matching `index.md row ... shows ... but the manifest has ...` lines.
  - Then `git status --porcelain -- generated` must be empty.
- **Wrong expectation:** the section 4.3 proof.
- **Malformed manifest does not crash:** copy `improvements.json` to the scratch directory, outside the repository; in the copy set one entry to `"id": []` and another to a null `issue_url`. Run `python3 scripts/validate-improvements.py --manifest <scratch copy>` from `improvements/`. Expect exit 1, error lines and no traceback.
- **build.py:** the `--offline` NOT checked output; a failed-refresh output, made by running without `gh` on the path, for example `env PATH=/nonexistent /usr/bin/python3 backlog/build.py` (the interpreter path is inferred); and the result of a refreshed run, checked by the owner, because it needs `gh`.

## 9. Risks, rollback and cost

**Risks:**
- **A mistyped Issue number that points at another real Issue.** It is caught only if another entry already uses that number (accepted residual, brief).
- **Open pull requests that add an entry.** After the merge, any open pull request that adds an entry with a null or malformed URL, or without a matching `index.md` row, fails CI (intended). The `IMP-073` registration must carry `issues/185` in both the manifest and `index.md` (condition). The registration pull requests of `IMP-072`, `IMP-073` and `IMP-074` merge one after the other, with `generated/` regenerated each time.
- **Working directory.** The checks read files relative to the working directory. Running from another directory produces "cannot read" errors, not a silent pass. CI runs from the checkout root (inferred from the default checkout action).
- **Stale or truncated export.** `build.py` labels these "NOT checked". The 200-item limit is now detected through `totalCount` instead of being silently missing.
- **Verification-discipline items this could repeat:** a check marked done that the code contradicts (mitigated by the required evidence); a green result that proves nothing (the self-check requires exactly one error per case); a fail-open check (the parser and the exception list fail closed); checking the wrong thing (the comparison is strictly by URL).

**Rollback:**
- Revert the pull request. There is no data, schema or infrastructure involved.
- The `index.md` row fix is correct on its own and may be kept.
- Each step reverts alone. The only dependency is that step 2's index fix keeps the step 2 check green.

**Cost:** about one day of agent work: the validator plus the self-check, the `build.py` block, and three short document edits (inferred, not measured). No runtime, no secret, no cloud cost. Cheaper option rejected: documentation only, without validator enforcement, which the owner already rejected on 2026-12-30.

## 10. Open questions and owner decisions

Decided by the owner on 2026-12-31 ("si" to the four recommendations):
- Q1: add `--limit 200` to the criterion 8b command text. Decided yes.
- Q2: `build.py` reports only; no exit code 1. Decided report-only.
- Q3: both fail-closed extras in `check_index` (an exception ID that gains an entry; a `records/` directory without an ID). Decided yes.
- Q4: no note on `project-check` in `backlog/README.md`. Decided skip.

Decided by the owner on 2026-12-31 (after the product gate):
- Q5: the `IMP-013` `plan_url` names a directory that does not exist (the real directory is `records/IMP-013-pf-rates-to-reference`). The fix is folded into `IMP-073`, which already changes the manifest and `generated/`. It stays out of `IMP-074`.
- `IMP-017` to `IMP-020` stay a named, self-expiring exception (`RECORDS_WITHOUT_ENTRY`).

Unverified:
- the live Project contents (only a stale local export was read);
- whether `pf-base` offers the `Ecosystem improvement` template, which is in `pf-improvements/.github/ISSUE_TEMPLATE/`;
- that the real repository passes with zero errors after the fix (to be shown by the coder's run).

**Product self-check:** value: no more Issues or IMPs without a counterpart, enforced in CI. In scope: the validator, `build.py`, `index.md` rows 48-49, and three documents. Out of scope: registering `IMP-017` to `IMP-020`, a CI step with `gh`, any `.github`, `.agents` or `pf-base` change, HIST content, and Project fields. Cost: about one day (inferred). No user data is deleted.

**Technical self-check:** the risks and rollback are in section 9. Level M holds because CI needs no change (`improvement-validation.yml` has no path filter on pull requests).
