#!/usr/bin/env python3
"""Build backlog/backlog.html from project-export.json, es.json and records/. Stdlib only, offline."""
import datetime
import glob
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
EXPORT = os.path.join(HERE, "project-export.json")
ES = os.path.join(HERE, "es.json")
OUT = os.path.join(HERE, "backlog.html")
EXCLUDED = {"Closed", "Superseded", "Released"}
ID_RE = re.compile(r"IMP-\d{3}")


def seed(path):
    """Create an ignored data file from its tracked *.example.* template when it does not exist yet."""
    ex = re.sub(r"(\.[^.]+)$", r".example\1", path)
    if not os.path.exists(path) and os.path.exists(ex):
        shutil.copyfile(ex, path)
        print("seed: %s created from %s (placeholder data)" % (os.path.basename(path), os.path.basename(ex)))


def die(msg):
    sys.exit("build.py: " + msg)


def load(path):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError) as e:
        die("cannot read %s: %s" % (path, e))


def refresh():
    """Fetch the Project export; replace EXPORT atomically only on a fully valid result."""
    env = {k: v for k, v in os.environ.items()
           if k.upper() not in ("HTTP_PROXY", "HTTPS_PROXY", "ALL_PROXY", "NO_PROXY")}
    try:
        r = subprocess.run(["gh", "project", "item-list", "1", "--owner", "mrturo-pf", "--format", "json", "--limit", "200"],
                           capture_output=True, text=True, env=env, timeout=60)
        if r.returncode != 0:
            err = (r.stderr or "").strip()
            raise RuntimeError("gh exited %d: %s%s" % (r.returncode, err[:200],
                               " (hint: gh auth refresh -s project)" if "scope" in err.lower() else ""))
        if not isinstance(json.loads(r.stdout).get("items"), list):
            raise ValueError("no 'items' list in output")
        fd, tmp = tempfile.mkstemp(dir=HERE, prefix=".export-", suffix=".tmp")
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                f.write(r.stdout)
            os.replace(tmp, EXPORT)
        finally:
            if os.path.exists(tmp):
                os.unlink(tmp)
        print("refresh: project-export.json updated from GitHub")
    except (OSError, ValueError, AttributeError, RuntimeError, subprocess.SubprocessError) as e:
        print("build.py: refresh FAILED (%s: %s); building from the existing export" % (type(e).__name__, e), file=sys.stderr)
        print("refresh: failed, using existing export")


seed(EXPORT)
seed(ES)
if "--offline" not in sys.argv[1:]:
    refresh()

data = load(EXPORT)
es = load(ES)
all_items = data["items"]
# Fall back to the "IMP-NNN" prefix of the title when the Project field is empty.
for _i in all_items:
    if not _i.get("improvement ID"):
        _m = re.match(r"(IMP-\d+)\b", _i.get("title") or "")
        if _m:
            _i["improvement ID"] = _m.group(1)
status_of = {i.get("improvement ID"): i.get("status") for i in all_items}
items = [i for i in all_items if i.get("status") not in EXCLUDED and i.get("improvement ID")]
items.sort(key=lambda i: (i.get("queue rank") is None, i.get("queue rank") or 0))
ids = [i["improvement ID"] for i in items]
idset = set(ids)
missing = [x for x in ids if x not in es or not es[x].get("titulo") or not es[x].get("resumen")]
if missing:
    die("es.json lacks titulo/resumen for: " + ", ".join(missing))

# ---- dependencies: hard lines only (Blocked by / Depends on / Blocks / Starts only after) ----
edges = {}  # (blocker, blocked) -> source text
outside = {x: set() for x in ids}  # ids that block x but are not pending


def add(blocker, blocked, src):
    if blocker == blocked:
        return
    if blocker in idset and blocked in idset:
        edges.setdefault((blocker, blocked), src)
    elif blocked in idset and blocker not in idset:
        outside[blocked].add(blocker)


def scan(me, text, label):
    for n, line in enumerate(text.splitlines(), 1):
        low = line.lower()
        src = "%s %s:%d: %s" % (me, label, n, line.strip()[:160])
        m = re.match(r"\W*(blocked by|depends on)\b(.*)", low)
        if m:
            for b in ID_RE.findall(line[len(line) - len(m.group(2)):]):
                add(b.upper(), me, src)
            continue
        m = re.match(r"\W*blocks\b(.*)", low)
        if m:
            for b in ID_RE.findall(line[len(line) - len(m.group(1)):]):
                add(me, b.upper(), src)
            continue
        m = re.search(r"starts only after(.*)", low)
        if m:
            for b in ID_RE.findall(line[len(line) - len(m.group(1)):]):
                add(b.upper(), me, src)
        for b in re.findall(r"(IMP-\d{3})`?\s+depends on", line):
            add(me, b, src)  # "<other> depends on <me>"


for it in items:
    me = it["improvement ID"]
    scan(me, it["content"].get("body") or "", "issue body")
    for d in glob.glob(os.path.join(ROOT, "records", me + "-*")):
        for fn in ("plan.md", "brief.md"):
            p = os.path.join(d, fn)
            if os.path.exists(p):
                with open(p, encoding="utf-8") as f:
                    scan(me, f.read(), fn)

# cycle check
succ = {x: [] for x in ids}
for a, b in edges:
    succ[a].append(b)
state = {}


def dfs(u, path):
    state[u] = 1
    for v in succ[u]:
        if state.get(v) == 1:
            die("dependency cycle: " + " -> ".join(path + [u, v]))
        if v not in state:
            dfs(v, path + [u])
    state[u] = 2


for x in ids:
    if x not in state:
        dfs(x, [])

# layers = longest path from roots
pred = {x: [] for x in ids}
for a, b in edges:
    pred[b].append(a)
layer = {}


def lay(x):
    if x not in layer:
        layer[x] = 0 if not pred[x] else 1 + max(lay(p) for p in pred[x])
    return layer[x]


for x in ids:
    lay(x)
linked = sorted({x for e in edges for x in e}, key=ids.index)
isolated = [x for x in ids if x not in linked]

# ---- layout: top-down tree ----
# The lowest queue rank is the root. Each item's children are its technical dependents plus, for the items
# with no technical blocker, the next item in queue order (rank edge). Rows = longest path over both kinds.
NW, NH, GX, GY, PAD = 230, 54, 24, 46, 20
roots = [x for x in ids if not pred[x]]  # ids are in queue-rank order
rank_edges = list(zip(roots, roots[1:]))
all_edges = list(edges) + rank_edges
all_pred = {x: [] for x in ids}
all_succ = {x: [] for x in ids}
for a, b in all_edges:
    all_pred[b].append(a)
    all_succ[a].append(b)
layer = {}


def lay2(x):
    if x not in layer:
        layer[x] = 0 if not all_pred[x] else 1 + max(lay2(p) for p in all_pred[x])
    return layer[x]


for x in ids:
    lay2(x)
cols = {}
for x in ids:
    cols.setdefault(layer[x], []).append(x)


def count_crossings(rows):
    """Edge pairs whose left-right order flips over the rows both span."""
    xs = {x: r for c in rows.values() for r, x in enumerate(c)}
    n = 0
    for i, (a, b) in enumerate(all_edges):
        for c, d in all_edges[i + 1:]:
            if max(layer[a], layer[c]) < min(layer[b], layer[d]) and (xs[a] - xs[c]) * (xs[b] - xs[d]) < 0:
                n += 1
    return n


def bary(x, nbrs, xs):
    v = [xs[n] for n in nbrs if n in xs]
    return sum(v) / len(v) if v else xs.get(x, 0)


# barycentre sweeps down and up, then adjacent swaps while the crossing count drops
order = {L: list(c) for L, c in cols.items()}
best, best_n = {L: list(c) for L, c in order.items()}, count_crossings(order)
for it in range(30):
    xs = {x: r for c in order.values() for r, x in enumerate(c)}
    rows_ = sorted(order)
    for L in (rows_ if it % 2 == 0 else reversed(rows_)):
        nb = all_pred if it % 2 == 0 else all_succ
        order[L].sort(key=lambda x: (bary(x, nb[x] or (all_succ[x] if it % 2 == 0 else all_pred[x]), xs), ids.index(x)))
        xs.update({x: r for r, x in enumerate(order[L])})
    n = count_crossings(order)
    if n < best_n:
        best, best_n = {L: list(c) for L, c in order.items()}, n
order = best
improved = True
while improved:
    improved = False
    for L in sorted(order):
        c = order[L]
        for r in range(len(c) - 1):
            before = count_crossings(order)
            c[r], c[r + 1] = c[r + 1], c[r]
            if count_crossings(order) < before:
                improved = True
            else:
                c[r], c[r + 1] = c[r + 1], c[r]
cols = order
pos = {}
for L in sorted(cols):
    for r, x in enumerate(cols[L]):
        pos[x] = (PAD + r * (NW + GX), PAD + L * (NH + GY))
W = PAD * 2 + max(len(c) for c in cols.values()) * (NW + GX) - GX if cols else 200
H = PAD * 2 + (max(cols) + 1) * (NH + GY) - GY if cols else 100

info = {}
for it in items:
    x = it["improvement ID"]
    info[x] = {
        "id": x,
        "rank": it.get("queue rank"),
        "status": it.get("status"),
        "size": it.get("size"),
        "type": it.get("work type") or "",
        "repos": [r.strip() for r in (it.get("affected repositories") or "").split(",") if r.strip()],
        "url": it["content"].get("url"),
        "titulo": es[x]["titulo"],
        "resumen": es[x]["resumen"],
        "blockedBy": sorted(a for a, b in edges if b == x),
        "blocks": sorted(b for a, b in edges if a == x),
        "done": sorted(f"{o} ({status_of[o]})" for o in outside[x] if status_of.get(o) in EXCLUDED),
    }


def short(t, n=27):
    return t if len(t) <= n else t[: n - 1].rstrip() + "…"


svg = ['<svg id="graph" xmlns="http://www.w3.org/2000/svg" viewBox="0 0 %d %d" width="%d" height="%d" role="img" aria-label="Árbol de dependencias entre tareas pendientes">' % (W, H, W, H),
       '<defs><marker id="arr" viewBox="0 0 10 10" refX="9" refY="5" markerWidth="7" markerHeight="7" orient="auto-start-reverse"><path d="M0,0 L10,5 L0,10 z" fill="context-stroke"/></marker></defs>']
for (a, b) in sorted(edges):
    x1, y1 = pos[a][0] + NW / 2, pos[a][1] + NH
    x2, y2 = pos[b][0] + NW / 2, pos[b][1]
    dy = max(20, (y2 - y1) / 2)
    svg.append('<path class="edge" data-from="%s" data-to="%s" d="M%g,%g C%g,%g %g,%g %g,%g" marker-end="url(#arr)"/>' % (a, b, x1, y1, x1, y1 + dy, x2, y2 - dy, x2, y2 - 2))
for a, b in rank_edges:
    x1, y1 = pos[a][0] + NW / 2, pos[a][1] + NH
    x2, y2 = pos[b][0] + NW / 2, pos[b][1]
    dy = max(20, (y2 - y1) / 2)
    svg.append('<path class="redge" data-from="%s" data-to="%s" d="M%g,%g C%g,%g %g,%g %g,%g" marker-end="url(#arr)"/>' % (a, b, x1, y1, x1, y1 + dy, x2, y2 - dy, x2, y2 - 2))
for x in ids:
    px, py = pos[x]
    i = info[x]
    svg.append('<g class="node" tabindex="0" role="link" data-id="%s" data-type="%s" transform="translate(%g,%g)" aria-label="%s"><title>%s</title>'
               '<rect width="%d" height="%d" rx="10"/><rect class="bar" width="5" height="%d" rx="2"/>'
               '<text class="nid" x="16" y="22">%s</text><text class="ntt" x="16" y="41">%s</text></g>' % (
                   x, html.escape(i["type"]), px, py, html.escape(x + " " + i["titulo"]), html.escape(x + " — " + i["titulo"]),
                   NW, NH, NH, x, html.escape(short(i["titulo"]))))
svg.append("</svg>")

mtime = datetime.datetime.fromtimestamp(os.path.getmtime(EXPORT)).strftime("%Y-%m-%d %H:%M")
payload = {"items": [info[x] for x in ids]}
payload_js = json.dumps(payload, ensure_ascii=False).replace("</", "<\\/")

TEMPLATE = open(os.path.join(HERE, "template.html"), encoding="utf-8").read()
page = (TEMPLATE.replace("%%DATA%%", payload_js).replace("%%SVG%%", "\n".join(svg))
        .replace("%%COUNT%%", str(len(ids))).replace("%%DATE%%", mtime).replace("%%LINKED%%", str(len(linked))))
with open(OUT, "w", encoding="utf-8") as f:
    f.write(page)

print("rows: %d, widest row: %d, crossings: %d" % (len(cols), max(len(c) for c in cols.values()), count_crossings(cols)))
print("OK: %d items, %d edges, %d rank edges, %d isolated -> %s" % (len(ids), len(edges), len(rank_edges), len(isolated), OUT))
for (a, b), s in sorted(edges.items()):
    print("EDGE %s -> %s   [%s]" % (a, b, s))
