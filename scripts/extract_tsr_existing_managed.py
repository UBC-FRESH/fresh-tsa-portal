#!/usr/bin/env python3
"""Extract existing-managed AU definition rows from acquired TSR data packages.

The TSR data packages use several layouts. The most common existing-managed
definition table (TSA 05 Table 6, TSA 27 Table 33) has rows of the form:

    501 601 Douglas fir, larch, pine good Plant 100 Fd50Cw20Sx20Lw10 ...

This script records the existing AU, future AU, label, and raw remainder. It does
not parse the yield tables or generate curves.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD_ROOT = ROOT / "full-builds"
OUT_DIR = ROOT / "data" / "tsr_existing_managed_aus"

ROW = re.compile(
    r"^\s*(?P<existing>5\d{2})\s+(?P<future>\d{3})\s+(?P<rest>.+)$"
)
HEADER_HINTS = (
    "existing managed",
    "existing and future managed",
    "growth and yield assumptions",
    "definition of analysis units",
)


def extract(text: str) -> list[dict[str, object]]:
    lines = text.splitlines()
    rows: list[dict[str, object]] = []
    for index, line in enumerate(lines):
        match = ROW.match(line)
        if not match:
            continue
        # Keep rows near an existing-managed table heading.
        window = "\n".join(lines[max(0, index - 120) : index + 1]).lower()
        if not any(hint in window for hint in HEADER_HINTS):
            continue
        rest = match.group("rest").strip()
        # Yield-table rows also start with 5xx followed by a 3-digit age; keep
        # only definition rows whose remainder starts with a label.
        if not rest or rest[0].isdigit():
            continue
        rows.append(
            {
                "existing_au": int(match.group("existing")),
                "future_au": int(match.group("future")),
                "raw": rest,
                "label": rest.split(" Plant ")[0].split(" P 100%")[0].strip(),
            }
        )
    # Deduplicate by AU pair, keeping the first occurrence.
    seen = set()
    unique = []
    for row in rows:
        key = (row["existing_au"], row["future_au"])
        if key in seen:
            continue
        seen.add(key)
        unique.append(row)
    return unique


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=OUT_DIR)
    args = parser.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    summary = {}
    for text_path in sorted(BUILD_ROOT.glob("tsa-*/reference/*.txt")):
        slug = text_path.parts[-3]
        text = text_path.read_text(encoding="utf-8", errors="ignore")
        rows = extract(text)
        summary[slug] = len(rows)
        if rows:
            payload = {
                "slug": slug,
                "source": str(text_path),
                "existing_managed_aus": rows,
            }
            (args.out_dir / f"{slug}.json").write_text(
                json.dumps(payload, indent=2) + "\n", encoding="utf-8"
            )
    print(json.dumps(summary, indent=2))
    print(f"wrote {args.out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
