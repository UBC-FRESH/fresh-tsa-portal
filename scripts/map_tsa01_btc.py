#!/usr/bin/env python3
"""Map TSA 01 analysis units to generated existing/future managed BTC curves.

The TSA 01 AU table is BEC + species-mix + SI level. The TSR Table 19/20 rows
are BEC group + leading species + species composition + SI. This mapper uses
species-set overlap and the SI level rank within the best-overlap candidates.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import pandas as pd

SPECIES_ALIASES = {
    "se": "sx",
    "sw": "sx",
    "sxw": "sx",
    "fd": "fdi",
    "ba": "bl",
    "pl": "pli",
    "hm": "hw",
}


def _species_set(text: str) -> set[str]:
    values = re.split(r"[+_]", text.lower())
    return {SPECIES_ALIASES.get(value, value) for value in values if value}


def _au_species(stratum_code: str) -> set[str]:
    return _species_set(str(stratum_code).split("_", 1)[-1])


def _candidate_rows(rows: list[dict[str, object]], target: set[str]) -> list[dict[str, object]]:
    scored = []
    for row in rows:
        species = {SPECIES_ALIASES.get(str(value).lower(), str(value).lower()) for value in row["species_composition"]}
        overlap = len(target & species) / max(len(target | species), 1)
        scored.append((overlap, float(row["site_index"]), row))
    scored.sort(key=lambda item: (-item[0], item[1]))
    if not scored:
        return []
    best_overlap = scored[0][0]
    # Keep the best-overlap tier, or the top 6 when the overlap is weak.
    tier = [item for item in scored if item[0] >= max(best_overlap, 0.25)]
    return [item[2] for item in tier[:6]]


def _pick(candidates: list[dict[str, object]], si_level: str) -> dict[str, object] | None:
    if not candidates:
        return None
    ordered = sorted(candidates, key=lambda row: float(row["site_index"]))
    if len(ordered) == 1:
        return ordered[0]
    if si_level == "L":
        return ordered[0]
    if si_level == "H":
        return ordered[-1]
    return ordered[len(ordered) // 2]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--au-table", type=Path, required=True)
    parser.add_argument("--existing-mapping", type=Path, required=True)
    parser.add_argument("--future-mapping", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--existing-output", type=Path, default=None)
    parser.add_argument("--future-output", type=Path, default=None)
    args = parser.parse_args()

    au_table = pd.read_csv(args.au_table)
    existing = json.loads(args.existing_mapping.read_text(encoding="utf-8"))
    future = json.loads(args.future_mapping.read_text(encoding="utf-8"))

    def _valid_features(path: Path | None) -> set[int] | None:
        if path is None or not path.is_file():
            return None
        frame = pd.read_csv(path)
        columns = [column for column in frame.columns if str(column).startswith("MVcon_")]
        return set(frame.loc[frame[columns].notna().any(axis=1), "feature_id"].astype(int))

    valid_existing = _valid_features(args.existing_output)
    valid_future = _valid_features(args.future_output)
    if valid_existing is not None:
        existing = [row for row in existing if int(row["feature_id"]) in valid_existing]
    if valid_future is not None:
        future = [row for row in future if int(row["feature_id"]) in valid_future]

    mapping = {}
    for row in au_table.itertuples(index=False):
        target = _au_species(row.stratum_code)
        existing_candidates = _candidate_rows(existing, target)
        future_candidates = _candidate_rows(future, target)
        existing_pick = _pick(existing_candidates, str(row.si_level))
        future_pick = _pick(future_candidates, str(row.si_level))
        mapping[str(int(row.au_id))] = {
            "stratum_code": str(row.stratum_code),
            "si_level": str(row.si_level),
            "existing_feature": int(existing_pick["feature_id"]) if existing_pick else None,
            "future_feature": int(future_pick["feature_id"]) if future_pick else None,
            "existing_si": float(existing_pick["site_index"]) if existing_pick else None,
            "future_si": float(future_pick["site_index"]) if future_pick else None,
        }

    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(mapping, indent=2) + "\n", encoding="utf-8")
    missing = sum(1 for value in mapping.values() if value["existing_feature"] is None)
    print(f"wrote {args.out} AUs={len(mapping)} missing={missing}")
    for key, value in list(mapping.items())[:6]:
        print(key, value)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
