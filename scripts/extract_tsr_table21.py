#!/usr/bin/env python3
"""Parse a TSR Table 21 regeneration-assumptions block into BTC input rows.

The table columns are Site index, Regen delay, Well-spaced stems/ha and eight
3-character species fields (Fd Cw Hw B S P Lw Decid). Leading blank species
fields are part of the 24-character block, so parse by fixed width, not by
splitting the whole line.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

SPECIES = ["Fd", "Cw", "Hw", "B", "S", "P", "Lw", "Decid"]
ROW = re.compile(r"^([A-Za-z]+\w*?)_(\w+)\s+(.*)$")


def _fix_si(text: str) -> str:
    return re.sub(r"(\d+)\.\s+(\d)", r"\1.\2", text)


def parse(text: str) -> list[dict]:
    rows: list[dict] = []
    for raw in text.splitlines():
        line = raw.rstrip()
        if not line or not line[0].isalpha() or "_" not in line:
            continue
        match = ROW.match(_fix_si(line))
        if not match:
            continue
        bec, group, rest = match.groups()
        parts = rest.split(None, 3)
        if len(parts) < 4:
            continue
        try:
            site_index = float(parts[0])
            delay = float(parts[1])
            density = int(float(parts[2]))
        except ValueError:
            continue
        block = parts[3]
        values = []
        for index in range(8):
            chunk = block[index * 3 : (index + 1) * 3].strip()
            values.append(int(chunk) if chunk.isdigit() else 0)
        if sum(values) <= 0:
            continue
        composition = [
            f"{species}{value}" for species, value in zip(SPECIES, values) if value > 0
        ]
        rows.append(
            {
                "raw": line,
                "table": "Table 21",
                "bec_group": bec,
                "leading_group": group,
                "species_composition": composition,
                "site_index": site_index,
                "regen_delay": delay,
                "density_planted": density,
                "density_natural": None,
            }
        )
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--text", type=Path, required=True)
    parser.add_argument("--slug", required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    rows = parse(args.text.read_text(encoding="utf-8"))
    payload = {"slug": args.slug, "source": str(args.text), "rows": rows}
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"parsed {len(rows)} rows -> {args.out}")
    for row in rows[:5]:
        print(row["bec_group"], row["leading_group"], row["site_index"], row["density_planted"], row["species_composition"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
