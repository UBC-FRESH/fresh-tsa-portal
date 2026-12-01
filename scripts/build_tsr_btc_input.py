#!/usr/bin/env python3
"""Build BTC managed-stand input rows from extracted TSR regeneration inputs.

The TSR data packages that do not publish 500-series yield tables still publish
the TIPSY regeneration inputs. This script converts the extracted Table 19/20
rows (BEC, leading species, SI, species composition, density) into the BTC
``03_input`` CSV format used by the TSA 07 workflow.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]

# TSR species token -> BTC species code.
SPECIES_MAP = {
    "fdi": "Fdi",
    "fd": "Fd",
    "lw": "Lw",
    "cw": "Cw",
    "hw": "Hw",
    "sx": "Sx",
    "sxw": "Sx",
    "bl": "Bl",
    "pli": "Pli",
    "pl": "Pli",
    "py": "Py",
    "pw": "Pw",
    "se": "Se",
    "sw": "Sw",
    "hm": "Hm",
    "ss": "Ss",
    "ba": "Ba",
    "at": "At",
    "ep": "Ep",
    "ac": "Ac",
    "yc": "Yc",
}
SI_COLUMNS = (
    "at_si", "ba_si", "bg_si", "bl_si", "cw_si", "dr_si", "ep_si", "fd_si",
    "hm_si", "hw_si", "lt_si", "lw_si", "pa_si", "pl_si", "pw_si", "py_si",
    "sb_si", "se_si", "ss_si", "sw_si", "sx_si", "yc_si",
)
TOKEN = re.compile(r"^([A-Za-z]+)\s*(\d{1,3})$")


def parse_composition(values: list[str]) -> list[tuple[str, int]]:
    parsed = []
    for value in values:
        match = TOKEN.match(str(value).strip())
        if not match:
            continue
        code = SPECIES_MAP.get(match.group(1).lower())
        if code is None:
            continue
        parsed.append((code, int(match.group(2))))
    total = sum(percent for _code, percent in parsed)
    if total <= 0:
        return []
    # Normalize to 100 so density allocation is exact.
    return [(code, percent * 100.0 / total) for code, percent in parsed]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inputs", type=Path, required=True)
    parser.add_argument("--table", required=True, help="Table 19 or Table 20")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--feature-start", type=int, default=21000)
    parser.add_argument("--oaf1", type=float, default=0.85)
    parser.add_argument("--oaf2", type=float, default=0.95)
    parser.add_argument("--planting-delay", type=int, default=2)
    parser.add_argument("--bec-zone", default="ICH")
    parser.add_argument("--mapping-out", type=Path, default=None)
    args = parser.parse_args()

    payload = json.loads(args.inputs.read_text(encoding="utf-8"))
    rows = [row for row in payload["rows"] if row.get("table") == args.table]
    rows = [row for row in rows if row.get("site_index") is not None]
    # Deduplicate identical composition/density/SI rows.
    seen = set()
    unique = []
    for row in rows:
        composition = parse_composition(row["species_composition"])
        if not composition:
            continue
        key = (
            tuple((code, round(percent, 3)) for code, percent in composition),
            int(row["density_planted"]),
            round(float(row["site_index"]), 2),
        )
        if key in seen:
            continue
        seen.add(key)
        unique.append((row, composition))

    output = []
    for index, (row, composition) in enumerate(unique):
        feature_id = args.feature_start + index
        density = float(row["density_planted"])
        si = float(row["site_index"])
        record = {
            "feature_id": feature_id,
            "bec_zone": args.bec_zone,
            "bec_subzone": "",
            "planting_delay": args.planting_delay,
            "planted_percent": 100,
            "oaf1": args.oaf1,
            "oaf2": args.oaf2,
            "opening_id": feature_id,
            "vri_ref_age": 0,
            "vri_ref_sph": 0,
        }
        for slot in range(1, 6):
            if slot <= len(composition):
                code, percent = composition[slot - 1]
                record[f"planted_species{slot}"] = code
                record[f"planted_density{slot}"] = int(round(density * percent / 100.0))
                record[f"genetic_worth{slot}"] = 0.0
            else:
                record[f"planted_species{slot}"] = ""
                record[f"planted_density{slot}"] = ""
                record[f"genetic_worth{slot}"] = ""
        for slot in range(1, 6):
            record[f"natural_species{slot}"] = ""
            record[f"natural_density{slot}"] = ""
        for column in SI_COLUMNS:
            record[column] = 0.0
        for code, _percent in composition:
            column = f"{code[:2].lower()}_si"
            if column in SI_COLUMNS:
                record[column] = si
        output.append(record)

    if args.mapping_out is not None:
        mapping_rows = []
        for index, (row, composition) in enumerate(unique):
            mapping_rows.append(
                {
                    "feature_id": args.feature_start + index,
                    "table": args.table,
                    "species_composition": [code for code, _pct in composition],
                    "species_percent": [round(pct, 1) for _code, pct in composition],
                    "site_index": float(row["site_index"]),
                    "density": int(row["density_planted"]),
                    "bec_group": row.get("bec_group"),
                    "leading_group": row.get("leading_group"),
                    "prefix": row.get("prefix"),
                }
            )
        args.mapping_out.parent.mkdir(parents=True, exist_ok=True)
        args.mapping_out.write_text(json.dumps(mapping_rows, indent=2) + "\n", encoding="utf-8")
        print(f"wrote {args.mapping_out} rows={len(mapping_rows)}")

    frame = pd.DataFrame(output)
    column_order = [
        "feature_id", "bec_zone", "bec_subzone",
        "planted_species1", "planted_species2", "planted_species3",
        "planted_species4", "planted_species5",
        "planted_density1", "planted_density2", "planted_density3",
        "planted_density4", "planted_density5",
        "genetic_worth1", "genetic_worth2", "genetic_worth3",
        "genetic_worth4", "genetic_worth5",
        "planting_delay", "planted_percent",
        "natural_species1", "natural_species2", "natural_species3",
        "natural_species4", "natural_species5",
        "natural_density1", "natural_density2", "natural_density3",
        "natural_density4", "natural_density5",
        "oaf1", "oaf2", "opening_id", "vri_ref_age", "vri_ref_sph",
        *SI_COLUMNS,
    ]
    frame = frame.reindex(columns=column_order)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(args.out, index=False)
    print(f"wrote {args.out} rows={len(frame)} table={args.table}")
    print(frame.head(3).to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
