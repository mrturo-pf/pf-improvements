"""Bash guard for the `pf-agt-backlog-server` agent (IMP-075 draft; mirrors operator_guard.py).

`readonly_bash.main()` would import this lazily for `agent_type == "pf-agt-backlog-server"`:
  "pass"  not the wrapper line: the normal read-only rules decide
  "ask"   the exact line `python3 -I <absolute wrapper path> start` in a normal (default) mode session
  "deny"  the wrapper line in any other mode or of any other shape
It never answers an explicit "allow": the owner confirms every start.
"""
from __future__ import annotations

import os
import re

WRAPPER = ".claude/hooks/pf_backlog_serve.py"
LINE = re.compile(r"^python3 -I (\S+) start$")
PASS = ("pass", None)


def evaluate(command: str, project_dir: str, permission_mode: object) -> tuple[str, str | None]:
    if "pf_backlog_serve.py" not in command:
        return PASS
    root = os.path.realpath(project_dir) if project_dir else ""
    match = LINE.match(command)
    if not (match and root and match.group(1) == os.path.join(root, WRAPPER)):
        return "deny", "the backlog wrapper must be the whole line: python3 -I <wrapper> start"
    if permission_mode != "default":
        return "deny", "the backlog-server agent works only in a normal (default) permission mode session"
    return "ask", "Start the local backlog server (127.0.0.1:8765, rebuilds from GitHub on each load). Confirm only if you quoted this command."
