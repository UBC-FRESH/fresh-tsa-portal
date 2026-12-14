#!/usr/bin/env python3
"""Refuse an absolute machine path in tracked code.

The build recipes and the scripts they call are clean: the recipe checker
refuses a path that names a machine. This gate covers the rest of the code, so a
new script cannot quietly carry one.

Every tracked file under ``scripts``, ``workflows``, ``portal`` and ``tests`` is
scanned for a path that starts at a machine root. A file that carries one has to
be listed in ``workflows/machine_path_allowlist.yaml`` with a reason,
so the exception is visible in review. An allowlist entry whose file no longer
carries a path is itself a finding, so the list can only shrink.

Generated records under ``data`` and ``scenarios`` are not scanned: they record
where they were produced, which is a different thing from a script that can only
run on one machine.
"""

from __future__ import annotations

import argparse
import re
import subprocess
from pathlib import Path

import yaml

PORTAL = Path(__file__).resolve().parents[1]
SCANNED = ("scripts", "workflows", "portal", "tests")
DEFAULT_ALLOWLIST = PORTAL / "workflows" / "machine_path_allowlist.yaml"

# a path that starts at a machine root: it has to begin the text or follow a
# separator, so a fragment of a longer relative path or a URL is not a finding
CANDIDATE = re.compile(
    r"""(?:^|(?<=[\s"'=(,:\[`]))/(?:srv|home|Users|mnt|opt|data)/[^\s"'`,;)]+""",
    re.MULTILINE,
)
# a regular expression that looks for machine paths is not itself a path
REGEX_META = set("()[]{}?*+$\\|")


def find_machine_paths(text: str) -> list[str]:
    """Return the absolute machine paths a file carries."""

    found = []
    for match in CANDIDATE.finditer(text):
        candidate = match.group(0)
        if REGEX_META & set(candidate):
            continue
        found.append(candidate)
    return found


def load_allowlist(path: Path) -> tuple[dict[str, str], list[dict]]:
    """Return the allowlist and the problems in the file itself."""

    if not path.is_file():
        return {}, [
            {
                "rule": "allowlist.missing",
                "path": str(path),
                "message": "the allowlist file is missing",
            }
        ]
    document = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    allowed: dict[str, str] = {}
    problems: list[dict] = []
    for entry in document.get("allowlist") or []:
        if not isinstance(entry, dict) or not entry.get("path"):
            problems.append(
                {
                    "rule": "allowlist.entry",
                    "path": str(path),
                    "message": "an entry needs a path",
                }
            )
            continue
        reason = str(entry.get("reason") or "").strip()
        if not reason:
            problems.append(
                {
                    "rule": "allowlist.missing_reason",
                    "path": str(entry["path"]),
                    "message": "an entry needs a reason",
                }
            )
            continue
        allowed[str(entry["path"])] = reason
    return allowed, problems


def check_files(root: Path, relatives: list[str], allowed: dict[str, str]) -> list[dict]:
    """Return the findings for a set of files under ``root``."""

    findings: list[dict] = []
    carrying: set[str] = set()
    for relative in relatives:
        try:
            text = (root / relative).read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        hits = find_machine_paths(text)
        if not hits:
            continue
        carrying.add(relative)
        if relative in allowed:
            continue
        more = f" and {len(hits) - 1} more" if len(hits) > 1 else ""
        findings.append(
            {
                "rule": "path.machine_path",
                "path": relative,
                "message": f"carries the absolute machine path {hits[0]!r}{more}",
            }
        )
    for relative in allowed:
        if relative not in relatives:
            findings.append(
                {
                    "rule": "allowlist.unknown_file",
                    "path": relative,
                    "message": "is not a scanned tracked file",
                }
            )
        elif relative not in carrying:
            findings.append(
                {
                    "rule": "allowlist.stale",
                    "path": relative,
                    "message": "carries no machine path any more; take it off the allowlist",
                }
            )
    return findings


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--allowlist", type=Path, default=DEFAULT_ALLOWLIST)
    args = parser.parse_args(argv)

    listed = subprocess.run(
        ["git", "ls-files", "--", *SCANNED], cwd=PORTAL, capture_output=True, text=True
    )
    if listed.returncode != 0:
        print(listed.stderr)
        return 1
    relatives = [line for line in listed.stdout.splitlines() if line.strip()]
    allowed, problems = load_allowlist(args.allowlist)
    findings = problems + check_files(PORTAL, relatives, allowed)

    print(f"files scanned: {len(relatives)}")
    print(f"allowlisted: {len(allowed)}")
    for finding in findings:
        print(f"  {finding['rule']}: {finding['path']} {finding['message']}")
    print(f"findings: {len(findings)}")
    return 1 if findings else 0


if __name__ == "__main__":
    raise SystemExit(main())
