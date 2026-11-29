#!/usr/bin/env python3
"""Find legacy PF service aliases in file paths and UTF-8 text."""

# Usage (run from the pf workspace repository root):
#   python3 improvements/scripts/check-service-name-remnants.py
#   python3 improvements/scripts/check-service-name-remnants.py path/to/root
#   python3 improvements/scripts/check-service-name-remnants.py --root modules/pf-svc-reference
#   python3 improvements/scripts/check-service-name-remnants.py --exclude-path records/archive
# The default root is the current working directory; its improvements/ directory
# is ignored automatically. Multiple roots and exclusions may be supplied by
# repeating the corresponding options. Exit codes:
# 0 means no remnants were found, 1 means findings were found, and 2 means the
# scan could not be completed. Each finding also includes the ISO-8601 timestamp
# of the last Git commit that changed its file. Historical pf-db migration files
# under modules/pf-db/alembic/versions are ignored when that timestamp is before
# 2026-11-21T00:00:00Z.

from __future__ import annotations

import argparse
import re
import subprocess
import sys
from dataclasses import dataclass
from datetime import date, datetime
from functools import lru_cache
from pathlib import Path

EVIDENCE_DIR = Path("records/IMP-018-active-service-name-normalization/evidence")
IGNORED_DIRECTORIES = {
    ".git",
    ".mypy_cache",
    ".pytest_cache",
    ".ruff_cache",
    ".tox",
    "__pycache__",
    "build",
    "coverage",
    "dist",
    "htmlcov",
    "node_modules",
    ".venv",
    "venv",
}
IGNORED_FILES = {".DS_Store", ".coverage"}
IGNORED_SUFFIXES = {".pdf"}
HISTORICAL_MIGRATION_CUTOFF = date(2026, 11, 21)


@dataclass(frozen=True)
class Finding:
    kind: str
    path: Path
    line: int | None = None
    detail: str = ""


def legacy_aliases() -> tuple[str, ...]:
    """Build aliases in fragments so this script does not report itself."""

    return (
        "pf" + "_backend_gateway",
        "pf" + "-backend-gateway",
        "pf" + "backendgateway",
        "pf" + "_backend",
        "pf" + "-backend",
        "pf" + "backend",
        "pf" + "_common",
        "pf" + "-common",
        "pf" + "common",
        "pf" + "_gateway_proxy",
        "pf" + "-gateway-proxy",
        "pf" + "gatewayproxy",
        "pf" + "_gateway",
        "pf" + "-gateway",
        "pf" + "gateway",
        "pf" + "_income",
        "pf" + "-income",
        "pf" + "income",
        "pf" + "_payroll",
        "pf" + "-payroll",
        "pf" + "payroll",
        "pf" + "_payrolls",
        "pf" + "-payrolls",
        "pf" + "payrolls",
        "pf" + "_rate",
        "pf" + "-rate",
        "pf" + "rate",
        "pf" + "_rates",
        "pf" + "-rates",
        "pf" + "rates",
        "pf" + "_reference",
        "pf" + "-reference",
        "pf" + "reference",
        "pf" + "_references",
        "pf" + "-references",
        "pf" + "references"
    )


def alias_pattern() -> re.Pattern[str]:
    aliases = sorted(legacy_aliases(), key=len, reverse=True)
    return re.compile("|".join(re.escape(alias) for alias in aliases), re.IGNORECASE)


def is_inventory_output(path: Path, root: Path) -> bool:
    relative = path.relative_to(root)
    evidence_parts = EVIDENCE_DIR.parts
    return (
        tuple(relative.parent.parts[-len(evidence_parts) :]) == evidence_parts
        and relative.name.startswith("remnants-")
        and relative.suffix == ".txt"
    )


def iter_files(root: Path, excluded: set[Path]) -> list[Path]:
    files: list[Path] = []
    ignored_directories = set(IGNORED_DIRECTORIES)
    if root.name != "improvements":
        ignored_directories.add("improvements")
    for directory, directories, filenames in __import__("os").walk(root):
        directory_path = Path(directory).resolve()
        if any(directory_path == path or path in directory_path.parents for path in excluded):
            directories[:] = []
            continue
        directories[:] = [
            name
            for name in directories
            if name not in ignored_directories
            and (directory_path / name).resolve() not in excluded
        ]
        for filename in filenames:
            path = directory_path / filename
            if (
                filename in IGNORED_FILES
                or path.suffix.lower() in IGNORED_SUFFIXES
                or is_inventory_output(path, root)
            ):
                continue
            if any(path == excluded_path or excluded_path in path.parents for excluded_path in excluded):
                continue
            files.append(path)
    return sorted(files)


def scan_paths(
    root: Path, pattern: re.Pattern[str], excluded: set[Path]
) -> list[Finding]:
    findings: list[Finding] = []
    for path in iter_files(root, excluded):
        relative = path.relative_to(root)
        for component in relative.parts:
            matches = pattern.findall(component)
            if matches:
                updated_at = last_updated_at(path)
                if is_ignored_historical_migration(path, updated_at):
                    continue
                findings.append(
                    Finding(
                        "path",
                        relative,
                        detail=(
                            f"aliases={','.join(matches)}; "
                            f"last_updated={updated_at}"
                        ),
                    )
                )
                break
    return findings


def scan_contents(
    root: Path, pattern: re.Pattern[str], excluded: set[Path]
) -> list[Finding]:
    findings: list[Finding] = []
    for path in iter_files(root, excluded):
        relative = path.relative_to(root)
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except (OSError, UnicodeDecodeError) as exc:
            findings.append(
                Finding(
                    "skipped",
                    relative,
                    detail=f"{exc.__class__.__name__}; inventory incomplete",
                )
            )
            continue
        for line_number, line in enumerate(lines, start=1):
            matches = pattern.findall(line)
            if matches:
                updated_at = last_updated_at(path)
                if is_ignored_historical_migration(path, updated_at):
                    continue
                findings.append(
                    Finding(
                        "content",
                        relative,
                        line_number,
                        (
                            f"aliases={','.join(matches)}; "
                            f"last_updated={updated_at}"
                        ),
                    )
                )
    return findings


@lru_cache(maxsize=None)
def last_updated_at(path: Path) -> str:
    """Return the last Git commit timestamp for a reported file."""

    repository = subprocess.run(
        ["git", "-C", str(path.parent), "rev-parse", "--show-toplevel"],
        capture_output=True,
        check=False,
        text=True,
    )
    git_root = repository.stdout.strip()
    if repository.returncode != 0 or not git_root:
        return "unknown (Git metadata unavailable)"

    relative_path = path.resolve().relative_to(Path(git_root).resolve())
    result = subprocess.run(
        ["git", "-C", git_root, "log", "-1", "--format=%cI", "--", str(relative_path)],
        capture_output=True,
        check=False,
        text=True,
    )
    timestamp = result.stdout.strip()
    return timestamp or "unknown (file not committed)"


def is_ignored_historical_migration(path: Path, updated_at: str) -> bool:
    """Ignore old pf-db migration history outside the active scan scope."""

    parts = path.resolve().parts
    marker = ("modules", "pf-db", "alembic", "versions")
    if not any(parts[index : index + len(marker)] == marker for index in range(len(parts))):
        return False
    if updated_at.startswith("unknown"):
        return False
    try:
        timestamp = datetime.fromisoformat(updated_at)
    except ValueError:
        return False
    return timestamp.date() < HISTORICAL_MIGRATION_CUTOFF


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Find legacy PF aliases in paths and UTF-8 file content."
    )
    parser.add_argument(
        "roots",
        nargs="*",
        type=Path,
        help="Directories to scan; defaults to the improvements repository",
    )
    parser.add_argument(
        "--root",
        dest="option_roots",
        action="append",
        default=[],
        type=Path,
        help="Additional directory to scan; may be repeated",
    )
    parser.add_argument(
        "--exclude-path",
        action="append",
        default=[],
        type=Path,
        help="Path relative to every root to exclude; may be repeated",
    )
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    roots = [*args.roots, *args.option_roots]
    if not roots:
        roots = [Path.cwd()]

    pattern = alias_pattern()
    all_findings: list[Finding] = []
    multiple_roots = len(roots) > 1
    resolved_roots: list[Path] = []

    for root_argument in roots:
        root = root_argument.resolve()
        if not root.is_dir():
            print(f"error: scan root is not a directory: {root}", file=sys.stderr)
            return 2
        resolved_roots.append(root)
        excluded = set()
        for excluded_argument in args.exclude_path:
            excluded_path = (root / excluded_argument).resolve()
            if excluded_path != root and root not in excluded_path.parents:
                print(
                    f"error: excluded path is outside scan root: {excluded_argument}",
                    file=sys.stderr,
                )
                return 2
            excluded.add(excluded_path)

        findings = scan_paths(root, pattern, excluded) + scan_contents(
            root, pattern, excluded
        )
        if multiple_roots:
            findings = [
                Finding(
                    finding.kind,
                    Path(root.name) / finding.path,
                    finding.line,
                    finding.detail,
                )
                for finding in findings
            ]
        all_findings.extend(findings)

    skipped = [finding for finding in all_findings if finding.kind == "skipped"]
    if skipped:
        for finding in skipped:
            print(f"{finding.kind}: {finding.path}: {finding.detail}", file=sys.stderr)
        print(f"Skipped {len(skipped)} file(s); inventory is incomplete", file=sys.stderr)
        return 2

    if not all_findings:
        scanned = ", ".join(str(root) for root in resolved_roots)
        print(f"No legacy service-name remnants found under {scanned}")
        return 0

    for finding in all_findings:
        location = str(finding.path)
        if finding.line is not None:
            location += f":{finding.line}"
        print(f"{finding.kind}: {location}: {finding.detail}")
    print(f"Found {len(all_findings)} legacy service-name remnant(s)", file=sys.stderr)
    return 1


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception:
        import traceback

        traceback.print_exc()
        raise SystemExit(2)
