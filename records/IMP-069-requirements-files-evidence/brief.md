# Brief: check `requirements*` files in the lockfile evidence script

Date: 2026-12-23

Status: draft; proposed by the owner (conversation, 2026-12-23: "Registremolos ahora"); intake gates pending; not registered

Level: M (one script and its tests in one repository, a design for what counts as unpinned; no contract, schema, deployment or trust-boundary change)

Type: security

Scope: Teach `scripts/quality/check-lockfiles.py` of `pf-base` to read tracked `requirements*.txt` files, which `IMP-064` left out as a stated limit ("supported but optional" in its brief; no module uses them today). Add one rule, `unpinned-requirement`, and keep every other rule, output field and exit code of `IMP-064` unchanged.

Related artifacts: `records/IMP-064-security-evidence-scripts` (criterion 6; plan change log of 2026-12-23), `scripts/quality/check-lockfiles.py`, `scripts/quality/README.md`, `scripts/quality/tests/`.

Product-review: approved with conditions (pf-agt-product-owner, 2026-12-23; register it deferred, do not build it now; conditions applied below)

Tech-review: approved with conditions (pf-agt-tech-lead, 2026-12-23; Level M confirmed; conditions applied below; the two choices left to the owner are marked)

Approved: pending

Superseded-by: none

## Problem

The checker reports `missing-lock` and install scripts for `pyproject.toml` and `package.json`, but a Python project that pins its dependencies in `requirements*.txt` gets no check at all, and its `limits` say so. No module uses such files today, so the gap is latent: the day one does, the reviewer's supply-chain evidence is silently empty for it.

## Objectives and acceptance criteria

1. WHEN a tracked file named `requirements*.txt` (any directory) has a requirement that is not pinned THE SYSTEM SHALL report a finding `unpinned-requirement` with the path and the package name in `detail`, and no other part of the line. A requirement is pinned only if, after joining lines continued with a backslash and removing extras (`foo[bar]==1`), the environment marker (`; ...`) and inline `--hash` options, it has exactly one `==X` without `*`, or `===X`. `==1.*`, `foo==1,<2`, `>=`, `~=` and a bare name are unpinned. verify: one test per case, built at test time in a temporary git repository.
2. WHEN a requirement is a URL, a VCS reference (`git+...`), a local path or `name @ url` THE SYSTEM SHALL report it as `unpinned-requirement` with the package name as `detail`, or a constant text when it has no name, and no part of the URL or of any credential in it shall appear in stdout, stderr or JSON. Package names must match an anchored, length-bounded regex. verify: a test plants a URL with a marker string and a credential-shaped fragment and asserts neither appears in any output.
3. WHEN a line is a comment, blank, or an option (`-r`, `-c`, `-e`, `--index-url`, `--hash`, and other `-`/`--` options) THE SYSTEM SHALL ignore it and never echo it (an option line can carry a credential). `-r` and `-c` includes are NOT followed and `-e` installs are not checked: only tracked files named `requirements*.txt` are checked, each on its own. (Tech condition 1: dropping include-following avoids path resolution, cycle guards and a new skip reason; the owner may ask to keep it, in which case the brief must first specify resolution against the including file, refusal of absolute and escaping paths and URLs, a visited set, one finding per package, and skipped/`incomplete` for untracked or symlinked targets.) verify: tests with each option kind and a credential-bearing `--index-url` line.
4. WHEN a `requirements*.txt` is a symlink, under a symlinked directory, oversized (more than 5 MiB) or unreadable THE SYSTEM SHALL skip it and set `incomplete`, as the other manifests are treated (the existing `load()` guards are reused). WHEN a file is malformed (not UTF-8, or a line that is not a comment, not an option and has no parsable requirement) THE SYSTEM SHALL fail the whole run with exit 2 and the constant error (fail-closed, as in `IMP-064`), no traceback and no content in any output. verify: tests per case; the malformed test plants a marker string and asserts it appears in neither stdout nor stderr.
5. WHEN the change ships THE SYSTEM SHALL update the `limits` entries (`check-lockfiles.py` lines 25 to 27) and `scripts/quality/README.md` (rules list and the limits section) so that `requirements*` is no longer listed as not checked, the rules list gains `unpinned-requirement`, and the remaining unchecked items are named: hash pinning, `requirements.in`, constraints files, `-r`/`-c` includes, `-e` editable installs, extras, and a `requirements/` directory layout whose files are not named `requirements*.txt`. verify: a test asserts the `limits` text no longer says requirements files are not checked; `check_docs.py --strict` reports 0 findings.
6. The existing tests of `IMP-064` still pass unchanged (the new tests are additions; the existing limits test only asserts `lockfileVersion`). verify: `python3 -m unittest discover -s scripts/quality/tests`.

## Non-objectives

- Following `-r`/`-c` includes, checking `-e` installs, hash pinning (`--require-hashes`), `requirements.in`, `constraints*.txt`, Pipfile, Poetry, Go or Docker ecosystems.
- Checking that a pinned version is not vulnerable (no network, no advisory data).
- A CI check or a workflow change; use stays one-off, as decided in `IMP-064`.
- Changing any module to use `requirements*` files.

## Trigger and priority

Trigger gate (product condition 1): this item cannot move to Approved or start until `IMP-050` decides how the images install dependencies, or a module adopts a `requirements*.txt` file, whichever comes first. If `IMP-050` settles on a tracked `uv.lock`, this item closes unreleased (Closed, superseded by that decision). Proposed Project fields: Status Planned, Priority Low, Size M, Queue rank 42 (after the current last item; it displaces nothing). It blocks nothing and is not in the Depends on or Blocked by of any other item. Roadmap: a deferred, trigger-gated group, not the open execution order.

No module uses `requirements*` today; the item exists because the owner asked for it. It has no deadline and is worth doing only before the first module adopts such a file; if `IMP-050` settles on a tracked `uv.lock` it closes unreleased.

## Affected repositories

`pf-base` (script, tests, README) and `pf-improvements` (records).

## Dependencies and order

- Depends on `IMP-064` merged (done 2026-12-23). No dependency on any other item; touch `scripts/quality/` only, so there is no overlap with role files.
- Tests are written first by `pf-agt-tester` in `scripts/quality/tests/`, then `pf-agt-coder` changes the script (the guards of `IMP-064` apply).
- Rollback: revert the pull request. Cost: no cloud cost; about 1-2 h of owner review (inferred).

## Queue

Position and Project `Queue rank` proposed at the intake review; the owner approves; the Project wins on a difference.
