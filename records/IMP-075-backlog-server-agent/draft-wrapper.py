#!/usr/bin/env python3
"""Start the backlog server detached (IMP-075 draft). Usage: python3 -I pf_backlog_serve.py start

No other verb, flag or port. Runs improvements/backlog/serve.py --no-open in its own session, records the
PID outside the repository, prints the URL and the PID. Refuses when a recorded process is still alive.
shortcut: the PID file is trusted as written by this wrapper, and a reused PID can cause a false refusal;
delete the file if so. Hooks are best-effort, not a sandbox.
"""
from __future__ import annotations

import os
import subprocess
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SERVE = ROOT / "improvements" / "backlog" / "serve.py"
PIDFILE = Path.home() / ".config" / "pf-agent-backlog" / "serve.pid"
URL = "http://127.0.0.1:8765/"


def alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
    except OSError:
        return False
    return True


def main(argv: list[str]) -> int:
    if argv != ["start"]:
        print("usage: pf_backlog_serve.py start", file=sys.stderr)
        return 2
    if PIDFILE.exists():
        try:
            old = int(PIDFILE.read_text().strip())
        except ValueError:
            old = 0
        if old and alive(old):
            print(f"refused: a server started earlier is still running (PID {old}); stop it first", file=sys.stderr)
            return 1
    PIDFILE.parent.mkdir(parents=True, exist_ok=True, mode=0o700)
    proc = subprocess.Popen([sys.executable, "-I", str(SERVE), "--no-open"], cwd=ROOT, start_new_session=True,
                            stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    time.sleep(1.0)
    if proc.poll() is not None:  # serve.py exits at once when the port is taken
        print("refused: " + (proc.stderr.read().decode(errors="replace").strip()[:300] or "server exited"), file=sys.stderr)
        return 1
    PIDFILE.write_text(str(proc.pid))
    print(f"started: {URL} PID {proc.pid} (stop with: kill {proc.pid})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
