#!/usr/bin/env python3
"""Extract managed-stand regeneration inputs from TSR data packages.

Several TSR data packages (Arrow, Bulkley, Kamloops, ...) do not publish
existing-managed yield tables. They publish the TIPSY regeneration inputs
(Table 19/20/28/29 style): BEC group, leading species, site index, species
composition, and initial density. This script extracts the table rows that
contain a species composition and a ``density / density`` pair.

It is a structured-input extractor, not a yield-table parser. The extracted
rows are the inputs needed to generate the curves with BTC.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD_ROOT = ROOT / "full-builds"
OUT_DIR = ROOT / "data" / "tsr_managed_regeneration_inputs"

SPECIES = re.compile(r"\b(?:Fdi|Fd|Lw|Cw|Hw|Sx|Sxw|Bl|Pli|Pl|Py|Pw|Se|Sw|Hm|Ss|Ba|At|Ep|Ac|Yc)\s*\d{1,3}\b")
DENSITY = re.compile(r"(\d{3,5})\s*/\s*(\d{3,5})")
SI = re.compile(r"(?<![\d.])(\d{1,2}\.\d)(?![\d.])")


TABLE_HEADING = re.compile(r"Table\s+(\d+)[\.\s]", re.IGNORECASE)
BEC_GROUP = re.compile(r"^((?:Moist|Wet|Dry|Lower|Woodland|Moist/Wet)[^A-Za-z]*(?:ICH|ESSF)[^ ]*)", re.IGNORECASE)
LEADING_GROUP = re.compile(r"^(Fdi/Lw|Fdi/Py|Cw|Hw|Sxw|Sxw/Bl|Bl|Pli|Pl)$", re.IGNORECASE)


def extract(text: str) -> list[dict[str, object]]:
    lines = text.splitlines()
    rows = []
    current_table = None
    bec_group = None
    leading_group = None
    for line in lines:
        heading = TABLE_HEADING.search(line)
        if heading and int(heading.group(1)) in (19, 20, 28, 29):
            current_table = f"Table {heading.group(1)}"
        compact = " ".join(line.split())
        bec_match = BEC_GROUP.match(compact)
        if bec_match:
            bec_group = bec_match.group(1).strip()
        leading_match = LEADING_GROUP.match(compact)
        if leading_match:
            leading_group = leading_match.group(1).strip()
        density = DENSITY.search(compact)
        species = SPECIES.findall(compact)
        if density is None or len(species) < 2:
            continue
        si = SI.findall(compact)
        prefix = compact[: density.start()].strip()
        rows.append(
            {
                "raw": compact,
                "table": current_table,
                "bec_group": bec_group,
                "leading_group": leading_group,
                "species_composition": species,
                "site_index": float(si[0]) if si else None,
                "density_planted": int(density.group(1)),
                "density_natural": int(density.group(2)),
                "prefix": prefix,
            }
        )
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=OUT_DIR)
    parser.add_argument("--slug", default=None)
    args = parser.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)
    summary = {}
    for text_path in sorted(BUILD_ROOT.glob("tsa-*/reference/*.txt")):
        slug = text_path.parts[-3]
        if args.slug and slug != args.slug:
            continue
        rows = extract(text_path.read_text(encoding="utf-8", errors="ignore"))
        summary[slug] = len(rows)
        if rows:
            (args.out_dir / f"{slug}.json").write_text(
                json.dumps(
                    {"slug": slug, "source": str(text_path), "rows": rows},
                    indent=2,
                )
                + "\n",
                encoding="utf-8",
            )
    print(json.dumps(summary, indent=2))
    print(f"wrote {args.out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
