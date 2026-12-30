#!/usr/bin/env python3
"""Serve backlog.html on localhost and rebuild it on every page load. Stdlib only.

    python3 backlog/serve.py            # starts the server and opens the page
    python3 backlog/serve.py --no-open  # starts the server only

Each request for the page runs build.py first (it refreshes the Project export from
GitHub, about 4 seconds), so opening or reloading the page shows the current queue.
Only the page is served: no directory listing and no other file. Bound to 127.0.0.1.
"""
import argparse
import errno
import html
import os
import subprocess
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

HERE = os.path.dirname(os.path.abspath(__file__))
PAGE = os.path.join(HERE, "backlog.html")
BUILD = os.path.join(HERE, "build.py")
LOCK = threading.Lock()  # one build at a time; a concurrent reload waits and reuses the result


def rebuild():
    """Run build.py; return None on success or a short error text."""
    try:
        done = subprocess.run([sys.executable, BUILD], capture_output=True, text=True, timeout=60)
    except subprocess.TimeoutExpired:
        return "build.py timed out after 60 s"
    if done.returncode != 0:
        return (done.stderr or done.stdout).strip().splitlines()[-1][:300] if (done.stderr or done.stdout).strip() else "build.py failed"
    refresh = [l for l in done.stdout.splitlines() if l.startswith("refresh:")]
    return refresh[0] if refresh and "failed" in refresh[0] else None


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path.split("?", 1)[0] not in ("/", "/backlog.html"):
            self.send_error(404)
            return
        with LOCK:
            problem = rebuild()
        try:
            with open(PAGE, "rb") as f:
                body = f.read()
        except OSError:
            self.send_error(500, "backlog.html does not exist and could not be built")
            return
        if problem:  # serve the last page, but say it is stale
            banner = ('<div style="background:#7a2e2e;color:#fff;padding:8px 14px;font:14px sans-serif">'
                      "Backlog not refreshed (showing the last build): %s</div>" % html.escape(problem)).encode()
            body = body.replace(b"<body>", b"<body>" + banner, 1)
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, fmt, *args):
        sys.stderr.write("serve: " + fmt % args + "\n")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--port", type=int, default=8765)
    ap.add_argument("--no-open", action="store_true", help="do not open the browser")
    args = ap.parse_args()
    try:
        server = ThreadingHTTPServer(("127.0.0.1", args.port), Handler)
    except OSError as e:
        if e.errno != errno.EADDRINUSE:
            raise
        sys.exit("serve: port %d is already in use, probably this server already running at "
                 "http://127.0.0.1:%d/ . Open that URL, stop the other process, or pass --port <other>."
                 % (args.port, args.port))
    url = "http://127.0.0.1:%d/" % args.port
    print("serve: %s (Ctrl+C to stop; every load rebuilds the page)" % url)
    if not args.no_open:
        threading.Timer(0.5, webbrowser.open, (url,)).start()
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nserve: stopped")


if __name__ == "__main__":
    main()
