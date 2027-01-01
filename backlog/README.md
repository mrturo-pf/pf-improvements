# Backlog view

Generates a single self-contained HTML page (`backlog.html`) with the pending
improvements: a ranked list in Spanish and a dependency graph. It is a local reading
aid. It is not a source of truth: status, priority and queue rank live in the GitHub
Project, and the records live in [`records/`](../records).

## Files

| File | Tracked | Role |
| --- | --- | --- |
| `build.py` | yes | The generator. Python 3, standard library only. |
| `serve.py` | yes | Local server that rebuilds the page on every load (see below). Python 3, standard library only. |
| `template.html` | yes | Page skeleton: CSS, markup and the page script. It holds no improvement data. |
| `project-export.example.json` | yes | Fictional sample of the Project export (3 items, one dependency). |
| `es.example.json` | yes | Fictional sample of the Spanish texts. |
| `project-export.json` | **ignored** | Real export of the GitHub Project (issue bodies, statuses, ranks, assignees). |
| `es.json` | **ignored** | Real Spanish title and summary for each pending improvement. |
| `backlog.html` | **ignored** | The generated page. Never edit it; regenerate it. |

The three ignored files hold issue information, so `.gitignore` excludes them. The
`*.example.json` files are the tracked, sanitized stand-ins and use only placeholder
IDs (`IMP-901` to `IMP-903`). Do not put real issue data in them.

## Keeping the page current

A static file cannot refresh itself, so `serve.py` serves it from `127.0.0.1` and runs
`build.py` on every request of the page (about 4 seconds, because the build refreshes the
Project export from GitHub):

```bash
python3 backlog/serve.py            # starts the server (port 8765) and opens the page
python3 backlog/serve.py --no-open  # server only; --port N to change the port
```

Start it once, then use the **↻ Refrescar** button in the page header (or reload the tab) to see the current queue. The button appears only when the page comes from the server; opened as a file it is hidden and the header explains how to rebuild. If the build fails
(GitHub unreachable, a pending item without Spanish text in `es.json`), the last page is
served with a red banner that gives the reason. It serves only the page (no other file, no
directory listing), is bound to localhost and stops with Ctrl+C. It is a local reading aid
like the page itself, not a service.

Start it from your own terminal, or with the `!` prefix in a session that allows it. An agent
session such as `pf-agt-orchestrator` cannot start it: its shell is read-only by design and the
server refreshes from GitHub and rewrites `backlog.html` (decision of `IMP-075`, declined 2027-01-01).

## Generating the page

Run from the `improvements` root, or from anywhere (paths are resolved from the
script's own location):

```bash
python3 backlog/build.py            # refresh the export from GitHub, then build
python3 backlog/build.py --offline  # build from the files already on disk
```

The script runs these steps in order:

1. **Seed.** If `project-export.json` or `es.json` does not exist, it is copied from
   its `.example.json` and a `seed:` line is printed. Existing files are never
   overwritten by this step. A page built from seeded files shows placeholder data.
2. **Refresh** (skipped with `--offline`). Runs
   `gh project item-list 1 --owner mrturo-pf --format json --limit 200` and replaces
   `project-export.json` only if the result is valid JSON with an `items` list. On any
   failure it prints `refresh: failed, using existing export` and builds from the
   file on disk, so a stale page is possible. Read the output.
3. **Select.** Keeps the items that have an `improvement ID` (or, when the field is empty, an `IMP-NNN` prefix in the title) and whose status is not
   `Closed`, `Superseded` or `Released`. They are ordered by `queue rank`, and items
   without a rank go last.
4. **Check texts.** Every selected item needs an entry in `es.json`.
5. **Resolve dependencies and lay out the graph.** See below.
6. **Write** `backlog.html` by filling the placeholders of `template.html`.

The last lines of the output list each dependency edge with the source line that
produced it. Use them to check that an arrow means what you intended.

## Requirements

- **Python 3.** No packages to install.
- **GitHub CLI (`gh`)** for the refresh only, authenticated with the `project` scope
  (`gh auth refresh -s project` if the script hints at a missing scope). `--offline`
  needs neither `gh` nor network access.
- **No proxy variables.** The script drops `HTTP_PROXY`, `HTTPS_PROXY`, `ALL_PROXY`
  and `NO_PROXY` before calling `gh`, as the ecosystem rules require.
- **Item limit.** The refresh asks for at most 200 items. If the Project grows past
  that, items are silently missing; raise `--limit` in `build.py`.

## Data contracts

### `project-export.json`

The raw output of `gh project item-list`: an object with an `items` list. The script
reads these fields of each item and ignores the rest:

| Field | Use |
| --- | --- |
| `improvement ID` | `IMP-NNN`; items without it are skipped |
| `status` | filters out closed work |
| `queue rank` | ordering |
| `size`, `work type`, `affected repositories` | shown on each card (repositories are comma separated) |
| `content.url` | link to the issue |
| `content.body` | scanned for dependencies |

### `es.json`

An object keyed by improvement ID, each value with two non-empty strings:

```json
{ "IMP-901": { "titulo": "Short title", "resumen": "One or two sentences." } }
```

The build stops with `es.json lacks titulo/resumen for: ...` if a pending item has no
entry. Add the texts for each newly pending improvement before building. Entries for
items that are no longer pending are ignored and can stay or be removed.

## How dependencies are found

The script reads text, not structured fields. It scans the issue body and, for each
pending ID, `plan.md` and `brief.md` of `records/<ID>-*/`. Only these line forms
create an edge (case-insensitive):

| Line in the text of improvement `X` | Edge |
| --- | --- |
| `Blocked by IMP-A` or `Depends on IMP-A` (at the start of the line) | A → X |
| `Blocks IMP-B` (at the start of the line) | X → B |
| `... starts only after IMP-A ...` (anywhere in the line) | A → X |
| `IMP-B depends on <X>` (the ID right before `depends on`) | X → B |

Consequences to keep in mind:

- Prose such as "see IMP-A" creates no edge. A dependency written in another form is
  invisible to the graph.
- An edge needs both ends pending. A blocker that is already closed is not drawn; it
  is listed on the card as a completed prerequisite.
- A dependency cycle stops the build with the path of the cycle. Fix the text that
  creates it.
- The graph is a top-down tree. Rows are the longest path over technical edges plus rank
  edges; the item with the lowest queue rank is the root. Every item with no technical
  blocker is joined to the next one in queue order by a dashed arrow (rank edge), so no
  item is unrelated. Rank edges are not dependencies: they are not in the cards' "Depends
  on" lists, the hover highlight or the cycle check. Items within a row are ordered by
  barycentre sweeps and adjacent swaps to cut edge crossings; the build prints the row
  count, the widest row and the crossing count.

## Changing the page

Edit `template.html`. It receives five values: `%%COUNT%%`, `%%LINKED%%` (items with at least one dependency), `%%DATE%%`
(modification time of the export, not of the build), `%%SVG%%` (the graph) and
`%%DATA%%` (the items as JSON). Keep those placeholders. The page has no external requests, so it opens
offline. Layout constants of the graph are at the top of the layout section in
`build.py`.

## Troubleshooting

| Symptom | Cause and fix |
| --- | --- |
| `refresh: failed, using existing export` | `gh` is missing, unauthenticated, lacks the `project` scope, or the network is blocked. Read the line printed to stderr. |
| `es.json lacks titulo/resumen for: ...` | A pending item has no texts. Add them. In a fresh clone it lists the real IDs because the refresh brought the real export while `es.json` is still the sample. |
| `dependency cycle: ...` | Two items block each other in their text. |
| The page shows `IMP-90x` items | Built from the seeded samples. Run without `--offline` and write your own `es.json`. |
| The date is old | The export is old: it shows the export's modification time. A page built from the seeded samples shows the day they were copied. |
