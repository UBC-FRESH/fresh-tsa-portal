#!/usr/bin/env python3
"""Rebuild a TSA managed-curve bundle from its published TSR regeneration model.

This is the contract-declared curve workflow for TSAs whose curves were flagged
as generic lane-generated inputs.  The TSR regeneration assumptions are read
from ``data/tsr_regeneration_assumptions`` and the analysis-unit mapping is
selected by the rules declared in the contract's ``regeneration_rebuild``
block.  The script:

1. builds the TIPSY ``03_input`` rows for every model analysis unit;
2. runs BatchTIPSY through ``femic.pipeline.tipsy.run_btc_cli``;
3. validates every output curve and aggregates multi-method regimes by their
   published method percentages;
4. installs the new treated curves into the base model-input bundle while
   leaving the VDYP natural curves unchanged;
5. writes the canonical bundle under the instance's provenance and mirrors it
   to the lane data directory;
6. records the input, crosswalk and output under ``provenance/tsr_regeneration``.

It refuses any contract without a ``regeneration_rebuild`` declaration and never
reads the obsolete generic lane ``03_input-tsaXX.csv`` / ``tipsy_params_tsaXX.xlsx``
files.

Environment for the BatchTIPSY runtime:
    FEMIC_BTC_INSTALL   path to the BatchTIPSY install directory
    FEMIC_BTC_WINEPREFIX path to the scratch Wine prefix
    FEMIC_BTC_DISPLAY   X display for Wine (default :99)

Usage:
    python scripts/rebuild_tsr_regeneration_bundle.py --slug tsa-02
    python scripts/rebuild_tsr_regeneration_bundle.py --slug tsa-04 --dry-run
"""

from __future__ import annotations

import argparse
import csv
import json
import os
import re
import shutil
import tempfile
from pathlib import Path
from typing import Callable

import numpy as np
import pandas as pd

import model_contracts as contracts

PORTAL = Path(__file__).resolve().parents[1]
WORKSPACE = PORTAL.parent
INSTANCES = WORKSPACE / "tsa-instances-consistent"
BUILDS = PORTAL / "full-builds"
DATA = PORTAL / "data" / "tsr_regeneration_assumptions"
AGES: tuple[int, ...] = tuple(range(0, 351, 10))

COLUMNS = [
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
    "at_si", "ba_si", "bg_si", "bl_si", "cw_si", "dr_si", "ep_si",
    "fd_si", "hm_si", "hw_si", "lt_si", "lw_si", "pa_si", "pl_si",
    "pw_si", "py_si", "sb_si", "se_si", "ss_si", "sw_si", "sx_si",
    "yc_si",
]
SI_COLUMNS = [column for column in COLUMNS if column.endswith("_si")]

Row = dict[str, object]


def _load_json(name: str) -> dict:
    path = DATA / name
    if not path.is_file():
        raise SystemExit(f"missing TSR regeneration assumptions: {path}")
    return json.loads(path.read_text(encoding="utf-8"))


def _au_frame(slug: str) -> pd.DataFrame:
    root = INSTANCES / slug
    au = pd.read_csv(root / "provenance" / "model_input_bundle" / "au_table.csv")
    universe_dir = root / "provenance" / "model_universe"
    universe = pd.read_feather(next(universe_dir.glob("*.feather")))
    if "au_id" not in universe.columns:
        raise SystemExit(f"{slug}: model universe has no au_id")
    area = pd.to_numeric(universe["AREA_HA"], errors="coerce").fillna(0.0)
    si = pd.to_numeric(universe["SITE_INDEX"], errors="coerce")
    age_col = "PROJ_AGE_1" if "PROJ_AGE_1" in universe.columns else ("F_AGE" if "F_AGE" in universe.columns else None)
    age = pd.to_numeric(universe[age_col], errors="coerce") if age_col else pd.Series(np.nan, index=universe.index)
    universe = universe.assign(_area=area, _si=si, _age=age)
    records = []
    for au_id, group in universe.groupby("au_id"):
        weights = group["_area"]
        positive = weights > 0
        si_ok = positive & group["_si"].notna()
        age_ok = positive & group["_age"].notna()
        mean_si = (
            float(np.average(group.loc[si_ok, "_si"], weights=group.loc[si_ok, "_area"]))
            if si_ok.any()
            else (float(group["_si"].mean()) if group["_si"].notna().any() else float("nan"))
        )
        mean_age = (
            float(np.average(group.loc[age_ok, "_age"], weights=group.loc[age_ok, "_area"]))
            if age_ok.any()
            else float("nan")
        )
        records.append(
            {
                "au_id": int(au_id),
                "area_ha": float(weights.sum()),
                "thlb_ha": float(pd.to_numeric(group["THLB_HA"], errors="coerce").fillna(0).sum()),
                "mean_si": mean_si,
                "mean_age": mean_age,
                "stands": int(len(group)),
            }
        )
    return au.merge(pd.DataFrame(records), on="au_id", how="left")


def _siteprod_by_au(slug: str) -> dict[int, float]:
    path = DATA / f"{slug}_siteprod_au_si.csv"
    if not path.is_file():
        raise SystemExit(f"missing site-productivity sample: {path}")
    frame = pd.read_csv(path)
    result: dict[int, float] = {}
    for row in frame.itertuples(index=False):
        if pd.notna(row.siteprod_si) and float(row.siteprod_si) > 0:
            result[int(row.au_id)] = float(row.siteprod_si)
    return result


SPECIES_BAND = {
    "Fdi": "FD", "Fd": "FD", "Fdc": "FD",
    "Pl": "PL", "Pli": "PL", "Py": "PY",
    "Sx": "SX", "Sw": "SW", "Se": "SE", "Ss": "SS",
    "Bl": "BL", "Ba": "BA", "B": "BL",
    "Hw": "HW", "Hm": "HM",
    "Cw": "CW", "Yc": "YC", "Cy": "YC",
    "Pw": "PW", "Lw": "LW", "Dr": "DR", "Pa": "PA", "At": "AT",
}


def _siteprod_species_by_au(slug: str) -> dict[int, dict[str, float]]:
    path = DATA / f"{slug}_siteprod_au_species_si.csv"
    if not path.is_file():
        raise SystemExit(f"missing species site-productivity sample: {path}")
    frame = pd.read_csv(path)
    result: dict[int, dict[str, float]] = {}
    for row in frame.itertuples(index=False):
        if pd.notna(row.siteprod_si) and float(row.siteprod_si) > 0:
            result.setdefault(int(row.au_id), {})[str(row.band).upper()] = float(row.siteprod_si)
    return result


def _site_for_species(
    species_si: dict[int, dict[str, float]],
    au_id: int,
    code: str,
    fallback: float,
) -> float:
    band = SPECIES_BAND.get(code, code[:2].upper())
    candidates = [band]
    if code in ("Sw", "Se", "Sx", "Ss"):
        candidates.append("SX")
    if code in ("Pa", "Py"):
        candidates.extend(["PL", "FD"])
    values = species_si.get(int(au_id), {})
    for candidate in candidates:
        value = values.get(candidate)
        if value is not None and np.isfinite(value) and value > 0:
            return float(value)
    return float(fallback)


def _site_class(value: float, thresholds: dict[str, list[float | None]]) -> str:
    for label in ("good", "medium", "poor", "low"):
        if label not in thresholds:
            continue
        low, high = thresholds[label]
        if low is not None and value < float(low):
            continue
        if high is not None and value > float(high):
            continue
        return label
    raise SystemExit(f"cannot classify site index {value} against {thresholds}")


def _blank_row() -> Row:
    return {column: "" for column in COLUMNS}


def _split_density(total: int, items: list[tuple[str, float]]) -> list[int]:
    total_percent = sum(percent for _, percent in items)
    if total_percent <= 0:
        raise ValueError("species composition percentages sum to zero")
    values = [int(round(total * percent / total_percent)) for _, percent in items]
    for index, (_code, percent) in enumerate(items):
        if percent > 0 and values[index] <= 0:
            values[index] = 1
    difference = int(total) - sum(values)
    if difference:
        largest = max(range(len(items)), key=lambda index: items[index][1])
        values[largest] += difference
        if values[largest] < 0:
            raise ValueError("density allocation became negative")
    return values


def _add_method(
    row: Row,
    *,
    feature_id: int,
    bec_zone: str,
    method: str,
    species: list[str],
    densities: list[int],
    site_indexes: dict[str, float],
    delay: float,
    oaf1: float,
    oaf2: float,
    genetic_worth: list[float] | None = None,
) -> Row:
    is_planted = str(method).lower().startswith("plant")
    row.update(
        {
            "feature_id": feature_id,
            "bec_zone": bec_zone,
            "bec_subzone": "",
            "planting_delay": round(float(delay), 1),
            "oaf1": round(float(oaf1), 4),
            "oaf2": round(float(oaf2), 4),
            "opening_id": feature_id,
            "vri_ref_age": 0,
            "vri_ref_sph": 0,
            "planted_percent": 100 if is_planted else 0,
        }
    )
    prefix = "planted" if is_planted else "natural"
    for slot in range(1, 6):
        if slot <= len(species) and species[slot - 1]:
            row[f"{prefix}_species{slot}"] = species[slot - 1]
            row[f"{prefix}_density{slot}"] = int(densities[slot - 1])
        else:
            row[f"{prefix}_density{slot}"] = 0
        row[f"genetic_worth{slot}"] = (
            round(float(genetic_worth[slot - 1]), 2)
            if genetic_worth and slot <= len(genetic_worth)
            else 0.0
        )
    for prefix_name in ("planted", "natural"):
        for slot in range(1, 6):
            column = f"{prefix_name}_density{slot}"
            if row[column] == "":
                row[column] = 0
    for column in SI_COLUMNS:
        row[column] = 0.0
    for code, value in site_indexes.items():
        column = f"{code[:2].lower()}_si"
        if column not in row:
            raise ValueError(f"no site-index column for species {code!r}")
        row[column] = round(float(value), 2)
    return row


def _top_five(composition: list[tuple[str, str, float]]) -> tuple[list[tuple[str, str, float]], list[str]]:
    ordered = sorted(composition, key=lambda item: (-item[2], item[1]))
    return ordered[:5], [raw for raw, _code, _pct in ordered[5:]]


# ---------------------------------------------------------------------------
# Per-TSA mapping builders.  Each returns (input_rows, crosswalk_records).
# ---------------------------------------------------------------------------

def build_tsa_02() -> tuple[list[Row], list[dict]]:
    assumptions = _load_json("tsa-02_table21.json")
    rows = assumptions["rows"]
    aus = _au_frame("tsa-02")
    group_of = {"BL": "SB", "SE": "SB", "PLI": "P", "PY": "P", "FDI": "FL", "LW": "FL", "CW": "O", "HW": "O"}
    gw_by_column = {"Fd": 2.3, "Lw": 20.4, "P": 6.4, "S": 10.1}
    species_map = {"Fd": "Fdi", "Cw": "Cw", "Hw": "Hw", "B": "Bl", "S": "Sx", "P": "Pl", "Lw": "Lw", "Decid": "At"}
    input_rows: list[Row] = []
    crosswalk: list[dict] = []
    for record in aus.itertuples(index=False):
        zone, species_token = str(record.stratum_code).split("_", 1)
        group = group_of[species_token]
        candidates = [
            row for row in rows
            if re.match(r"^(ESSF|ICH|IDF|MS|PP)", row["name"].split("_")[0]).group(1).upper() == zone
            and row["name"].split("_")[-1] == group
        ]
        if not candidates:
            raise SystemExit(f"tsa-02: no Table 21 row for {record.stratum_code} ({zone}/{group})")
        if not np.isfinite(record.mean_si):
            raise SystemExit(f"tsa-02: no area-weighted VRI site index for AU {record.au_id}")
        pick = min(candidates, key=lambda row: (abs(row["site_index"] - record.mean_si), row["name"]))
        composition = []
        for column, percent in pick["composition"].items():
            raw = column
            if raw == "P":
                code = "Py" if species_token == "PY" else "Pl"
            else:
                code = species_map[raw]
            composition.append((raw, code, float(percent)))
        top, dropped = _top_five(composition)
        densities = _split_density(int(pick["density"]), [(code, pct) for _raw, code, pct in top])
        gw = [gw_by_column.get(raw, 0.0) for raw, _code, _pct in top]
        row = _blank_row()
        _add_method(
            row,
            feature_id=int(record.au_id),
            bec_zone=zone,
            method="planted",
            species=[code for _raw, code, _pct in top],
            densities=densities,
            site_indexes={code: float(pick["site_index"]) for _raw, code, _pct in top},
            delay=float(pick["regen_delay"]),
            oaf1=0.85,
            oaf2=0.95,
            genetic_worth=gw,
        )
        input_rows.append(row)
        crosswalk.append(
            {
                "au_id": int(record.au_id),
                "stratum_code": record.stratum_code,
                "si_level": record.si_level,
                "mean_vri_si": round(float(record.mean_si), 2),
                "tsr_row": pick["name"],
                "tsr_si": pick["site_index"],
                "tsr_regen_delay": pick["regen_delay"],
                "tsr_density": pick["density"],
                "composition": [{"species": code, "percent": pct} for _raw, code, pct in top],
                "dropped_minor_species": dropped,
                "genetic_worth": gw,
                "oaf1": 0.85,
                "oaf2": 0.95,
                "feature_id": int(record.au_id),
            }
        )
    return input_rows, crosswalk


def build_tsa_04() -> tuple[list[Row], list[dict]]:
    assumptions = _load_json("tsa-04_table29.json")
    by_unit: dict[int, dict] = {}
    for row in assumptions["rows"]:
        for unit in row["analysis_units"]:
            by_unit[int(unit)] = row
    classes = assumptions["table8_classes"]
    aus = _au_frame("tsa-04")
    groups = {"SX": "Spruce", "PL": "Pine", "BL": "Balsam", "HM": "Hemlock", "HW": "Hemlock"}
    units = {
        "coastal": {
            "Spruce": {"good": 1, "medium": 2, "poor": 3},
            "Pine": {"good": 4, "medium": 5, "poor": 6},
            "Balsam": {"good": 7, "medium": 8, "poor": 9},
            "Hemlock": {"good": 10, "medium": 11, "poor": 12},
        },
        "interior": {
            "Spruce": {"good": 21, "medium": 22, "poor": 23},
            "Pine": {"good": 24, "medium": 25, "poor": 26},
            "Balsam": {"good": 27, "medium": 28, "poor": 29},
        },
    }
    input_rows: list[Row] = []
    crosswalk: list[dict] = []
    feature_id = 4000
    for record in aus.itertuples(index=False):
        zone, species_token = str(record.stratum_code).split("_", 1)
        region = "interior" if zone in ("BWBS", "SWB") else "coastal"
        group = groups[species_token]
        si = float(record.mean_si)
        thresholds = classes[region][group]
        productivity = None
        for label in ("good", "medium", "poor"):
            low, high = thresholds[label]
            if (low is None or si >= float(low)) and (high is None or si <= float(high)):
                productivity = label
                break
        if productivity is None:
            raise SystemExit(f"tsa-04: cannot classify site index {si} for {record.au_id}")
        unit = units[region][group][productivity]
        regime = by_unit[unit]
        features: list[list[object]] = []
        for method in regime["methods"]:
            feature_id += 1
            composition = [
                (entry["species"], entry["species"], float(entry["percent"]))
                for entry in method["composition"]
            ]
            if len(composition) > 5:
                raise SystemExit(f"tsa-04: unit {unit} method has more than 5 species")
            densities = _split_density(int(method["initial_density"]), [(code, pct) for _raw, code, pct in composition])
            row = _blank_row()
            _add_method(
                row,
                feature_id=feature_id,
                bec_zone=zone,
                method="planted" if str(method["method"]).lower().startswith("plant") else "natural",
                species=[code for _raw, code, _pct in composition],
                densities=densities,
                site_indexes={code: si for _raw, code, _pct in composition},
                delay=float(regime["regen_delay"]),
                oaf1=1.0 - float(regime["oaf1_pct"]) / 100.0,
                oaf2=1.0 - float(regime["oaf2_pct"]) / 100.0,
                genetic_worth=[0.0] * len(composition),
            )
            input_rows.append(row)
            features.append([feature_id, float(method["percent"]) / 100.0])
        crosswalk.append(
            {
                "au_id": int(record.au_id),
                "stratum_code": record.stratum_code,
                "si_level": record.si_level,
                "mean_vri_si": round(si, 2),
                "region": region,
                "species_group": group,
                "productivity_class": productivity,
                "tsr_unit": unit,
                "regen_delay": regime["regen_delay"],
                "oaf1": 1.0 - float(regime["oaf1_pct"]) / 100.0,
                "oaf2": 1.0 - float(regime["oaf2_pct"]) / 100.0,
                "methods": regime["methods"],
                "features": features,
            }
        )
    return input_rows, crosswalk


def build_tsa_17() -> tuple[list[Row], list[dict]]:
    assumptions = _load_json("tsa-17_appendix_a.json")
    rows = assumptions["rows"]
    aus = _au_frame("tsa-17")
    letter_of = {"BL": "B", "S": "S", "HW": "H", "CW": "C", "PL": "P"}
    species_map = {"SW": "Sw", "PL": "Pl", "BL": "Bl", "FD": "Fdi", "CW": "Cw", "HW": "Hw"}
    input_rows: list[Row] = []
    crosswalk: list[dict] = []
    for record in aus.itertuples(index=False):
        zone, species_token = str(record.stratum_code).split("_", 1)
        letter = letter_of[species_token]
        candidates = [row for row in rows if row["zone"] == zone and row["letter"] == letter]
        if not candidates:
            raise SystemExit(f"tsa-17: no Appendix A units for {record.stratum_code}")
        # The model SI levels L/M/H are the lower/middle/upper quantiles of the
        # stratum's site index; map them to the Appendix A units sorted by their
        # published site index (ties by unit number).
        candidates = sorted(candidates, key=lambda row: (row["site_index"], row["number"]))
        rank = {"L": 0, "M": 1, "H": 2}[str(record.si_level)]
        pick = candidates[min(rank, len(candidates) - 1)]
        composition = [
            (entry["species"], species_map.get(entry["species"], entry["species"].capitalize()), float(entry["percent"]))
            for entry in pick["composition"]
        ]
        if len(composition) > 5:
            raise SystemExit(f"tsa-17: unit {pick['unit']} has more than 5 species")
        densities = _split_density(int(pick["stocking"]), [(code, pct) for _raw, code, pct in composition])
        genetic_worth = [
            float(pick["spc1_gw"]) if index == 0 else (float(pick["spc2_gw"]) if index == 1 else 0.0)
            for index in range(len(composition))
        ]
        row = _blank_row()
        _add_method(
            row,
            feature_id=int(record.au_id),
            bec_zone=zone,
            method="planted",
            species=[code for _raw, code, _pct in composition],
            densities=densities,
            site_indexes={code: float(pick["site_index"]) for _raw, code, _pct in composition},
            delay=float(pick["regen_delay"]),
            oaf1=float(pick["oaf1"]),
            oaf2=float(pick["oaf2"]),
            genetic_worth=genetic_worth,
        )
        input_rows.append(row)
        crosswalk.append(
            {
                "au_id": int(record.au_id),
                "stratum_code": record.stratum_code,
                "si_level": record.si_level,
                "mean_vri_si": round(float(record.mean_si), 2) if pd.notna(record.mean_si) else None,
                "tsr_unit": pick["unit"],
                "tsr_si": pick["site_index"],
                "tsr_regen_delay": pick["regen_delay"],
                "stocking": pick["stocking"],
                "composition": [{"species": code, "percent": pct} for _raw, code, pct in composition],
                "genetic_worth": genetic_worth,
                "oaf1": pick["oaf1"],
                "oaf2": pick["oaf2"],
                "feature_id": int(record.au_id),
            }
        )
    return input_rows, crosswalk


def build_tsa_22() -> tuple[list[Row], list[dict]]:
    assumptions = _load_json("tsa-22_documented_defaults.json")
    defaults = assumptions["defaults"]
    siteprod = _siteprod_by_au("tsa-22")
    aus = _au_frame("tsa-22")
    species_map = {"FD": "Fdi", "FDI": "Fdi", "PL": "Pl", "PLI": "Pl", "PY": "Py", "HW": "Hw", "CW": "Cw", "BL": "Bl", "SE": "Se", "SX": "Sx"}
    input_rows: list[Row] = []
    crosswalk: list[dict] = []
    for record in aus.itertuples(index=False):
        zone, species_token = str(record.stratum_code).split("_", 1)
        code = species_map[species_token]
        si = siteprod.get(int(record.au_id))
        if si is None or not np.isfinite(si):
            raise SystemExit(f"tsa-22: provincial site-productivity SI missing for AU {record.au_id}")
        row = _blank_row()
        _add_method(
            row,
            feature_id=int(record.au_id),
            bec_zone=zone,
            method="planted",
            species=[code],
            densities=[int(defaults["planting_density"])],
            site_indexes={code: si},
            delay=float(defaults["regen_delay"]),
            oaf1=float(defaults["oaf1"]),
            oaf2=float(defaults["oaf2"]),
            genetic_worth=[float(defaults["genetic_worth"])],
        )
        input_rows.append(row)
        crosswalk.append(
            {
                "au_id": int(record.au_id),
                "stratum_code": record.stratum_code,
                "si_level": record.si_level,
                "mean_vri_si": round(float(record.mean_si), 2) if pd.notna(record.mean_si) else None,
                "siteprod_si": round(si, 2),
                "species": code,
                "density": int(defaults["planting_density"]),
                "regen_delay": float(defaults["regen_delay"]),
                "oaf1": float(defaults["oaf1"]),
                "oaf2": float(defaults["oaf2"]),
                "genetic_worth": float(defaults["genetic_worth"]),
                "feature_id": int(record.au_id),
            }
        )
    return input_rows, crosswalk


def build_tsa_25() -> tuple[list[Row], list[dict]]:
    assumptions = _load_json("tsa-25_table19.json")
    table = assumptions["rows"]
    siteprod = _siteprod_by_au("tsa-25")
    aus = _au_frame("tsa-25")
    species_map = {"CW": "Cw", "HW": "Hw", "SS": "Ss"}

    def bounds(label: str) -> tuple[int, int] | None:
        match = re.match(r"^(\d+)to(\d+)$", label)
        return (int(match.group(1)), int(match.group(2))) if match else None

    input_rows: list[Row] = []
    crosswalk: list[dict] = []
    for record in aus.itertuples(index=False):
        zone, species_token = str(record.stratum_code).split("_", 1)
        candidates = [row for row in table if row["species"] == species_token]
        si = siteprod.get(int(record.au_id))
        zero_area = False
        if si is None or not np.isfinite(si):
            if int(record.au_id) == 2502001:
                # Zero-area CWH_HW medium AU: use the TSR Table 17 HW species
                # average SI 22.6 and the containing Table 19 density class.
                si = 22.6
                zero_area = True
            else:
                raise SystemExit(f"tsa-25: provincial site-productivity SI missing for AU {record.au_id}")
        contained = [row for row in candidates if bounds(row["site_index_class"]) and bounds(row["site_index_class"])[0] <= si <= bounds(row["site_index_class"])[1]]
        if contained:
            pick = min(contained, key=lambda row: abs(float(row["average_site_index"]) - si))
        else:
            pick = min(candidates, key=lambda row: (abs(float(row["average_site_index"]) - si), row["site_index_class"]))
        code = species_map[species_token]
        row = _blank_row()
        _add_method(
            row,
            feature_id=int(record.au_id),
            bec_zone=zone,
            method="planted",
            species=[code],
            densities=[int(pick["average_stems_per_ha"])],
            site_indexes={code: si},
            delay=0.0,
            oaf1=0.85,
            oaf2=0.95,
            genetic_worth=[0.0],
        )
        input_rows.append(row)
        crosswalk.append(
            {
                "au_id": int(record.au_id),
                "stratum_code": record.stratum_code,
                "si_level": record.si_level,
                "mean_vri_si": round(float(record.mean_si), 2) if pd.notna(record.mean_si) else None,
                "siteprod_si": round(si, 2),
                "zero_area_au": zero_area,
                "tsr_class": f"{species_token} {pick['site_index_class']}",
                "tsr_class_density": pick["average_stems_per_ha"],
                "tsr_class_si": pick["average_site_index"],
                "species": code,
                "oaf1": 0.85,
                "oaf2": 0.95,
                "feature_id": int(record.au_id),
            }
        )
    return input_rows, crosswalk


def build_tsa_30() -> tuple[list[Row], list[dict]]:
    assumptions = _load_json("tsa-30_table17.json")
    table = assumptions["rows"]
    aus = _au_frame("tsa-30")

    def regime(name: str, band: str | None = None) -> dict:
        for row in table:
            if row["analysis_unit"] != name:
                continue
            if band is None or row["site_index_band"] == band:
                return row
        raise SystemExit(f"tsa-30: no Table 17 row for {name} {band}")

    input_rows: list[Row] = []
    crosswalk: list[dict] = []
    feature_id = 3000
    for record in aus.itertuples(index=False):
        zone, species_token = str(record.stratum_code).split("_", 1)
        si = float(record.mean_si)
        age = float(record.mean_age) if pd.notna(record.mean_age) else None
        feature_id += 1
        row = _blank_row()
        if species_token in ("FDC", "FDI"):
            band = "< 20" if si < 20 else "21+"
            found = regime("Fir leading", band)
            code = "Fdc" if zone in ("CWH", "MH", "CDF") else "Fdi"
            species = [code]
            density = int(found["density"])
            gw = [2.0]
        elif species_token == "SE":
            found = regime("Spruce")
            code = "Sw"
            species = [code]
            density = int(found["density"])
            gw = [2.0]
        elif species_token == "CW":
            band = "< 100 years" if (age is not None and age < 100) else "100+ years"
            found = regime("Cedar – " + band)
            code = "Cw"
            species = [code]
            density = int(found["density"])
            gw = [2.0]
        elif species_token in ("HW", "HM", "BA", "BL"):
            if si < 14:
                band = "< 14"
            elif si <= 21:
                band = "15-21"
            else:
                band = "> 21"
            found = regime("Hemlock/Balsam", band)
            code = "Hw"
            species = [code]
            density = 1700
            gw = [0.0]
        elif species_token in ("DR", "MB"):
            found = regime("Alder")
            code = "Fdc" if zone in ("CWH", "MH", "CDF") else "Fdi"
            species = [code, "Dr"]
            density = 1200
            gw = [2.0, 0.0]
        else:
            raise SystemExit(f"tsa-30: no Table 17 mapping for {record.stratum_code}")
        if species_token in ("DR", "MB"):
            densities = _split_density(density, [("Fd", 75), ("Dr", 25)])
            si_map = {code: si, "Dr": si}
        else:
            densities = [density]
            si_map = {code: si}
        _add_method(
            row,
            feature_id=feature_id,
            bec_zone=zone,
            method=found["method"],
            species=species,
            densities=densities,
            site_indexes=si_map,
            delay=float(found["regen_delay"]),
            oaf1=1.0 - float(found["oaf1_pct"]) / 100.0,
            oaf2=1.0 - float(found["oaf2_pct"]) / 100.0,
            genetic_worth=gw,
        )
        input_rows.append(row)
        crosswalk.append(
            {
                "au_id": int(record.au_id),
                "stratum_code": record.stratum_code,
                "si_level": record.si_level,
                "mean_vri_si": round(si, 2),
                "mean_age": round(age, 1) if age is not None else None,
                "tsr_analysis_unit": found["analysis_unit"],
                "tsr_site_index_band": found["site_index_band"],
                "regime": f"{found['analysis_unit']} {found['site_index_band']}".strip(),
                "species": species,
                "density": densities,
                "regen_delay": found["regen_delay"],
                "oaf1": 1.0 - float(found["oaf1_pct"]) / 100.0,
                "oaf2": 1.0 - float(found["oaf2_pct"]) / 100.0,
                "genetic_worth": gw,
                "feature_id": feature_id,
            }
        )
    return input_rows, crosswalk


def build_tsa_10() -> tuple[list[Row], list[dict]]:
    assumptions = _load_json("tsa-10_table23.json")
    rows = assumptions["rows"]
    by_key = {(row["group"], row["site_class"]): row for row in rows}
    thresholds = assumptions["site_index_thresholds"]
    aus = _au_frame("tsa-10")
    root = INSTANCES / "tsa-10"
    universe = pd.read_feather(next((root / "provenance" / "model_universe").glob("*.feather")))
    area = pd.to_numeric(universe["AREA_HA"], errors="coerce").fillna(0.0)
    si = pd.to_numeric(universe["SITE_INDEX"], errors="coerce")
    age_col = "F_AGE" if "F_AGE" in universe.columns else "PROJ_AGE_1"
    age = pd.to_numeric(universe[age_col], errors="coerce")
    group_of = {
        "CWH_AC": "cottonwood",
        "CWH_BA": "balsam",
        "CWH_H": "western_hemlock",
        "CWH_HW": "western_hemlock",
        "CWH_HM": "mountain_hemlock",
        "MH_H": "mountain_hemlock",
        "MH_HW": "mountain_hemlock",
        "MH_HM": "mountain_hemlock",
    }
    raw_by_au = {
        int(au_id): (
            area.loc[group.index].to_numpy(dtype=float),
            si.loc[group.index].to_numpy(dtype=float),
            age.loc[group.index].to_numpy(dtype=float),
        )
        for au_id, group in universe.groupby("au_id")
    }
    input_rows: list[Row] = []
    crosswalk: list[dict] = []
    for record in aus.itertuples(index=False):
        au_id = int(record.au_id)
        stratum = str(record.stratum_code)
        group = group_of.get(stratum)
        if group is None:
            raise SystemExit(f"tsa-10: no published group mapping for stratum {stratum}")
        area_values, si_values, age_values = raw_by_au.get(au_id, (None, None, None))
        if area_values is None:
            adjusted_values = np.array([float(record.mean_si)])
            area_values = np.array([1.0])
        else:
            adjusted_values = si_values.copy()
            if stratum in ("CWH_HW", "CWH_H"):
                mask = np.isfinite(age_values) & (age_values > 140.0)
                adjusted_values = np.where(mask, adjusted_values + 10.0, adjusted_values)
        ok = np.isfinite(adjusted_values) & (area_values > 0)
        adjusted_si = (
            float(np.average(adjusted_values[ok], weights=area_values[ok]))
            if ok.any()
            else float(record.mean_si)
        )
        if not np.isfinite(adjusted_si):
            raise SystemExit(f"tsa-10: no site index for AU {au_id}")
        site_class = "all" if group == "cottonwood" else _site_class(adjusted_si, thresholds[group])
        published = by_key.get((group, site_class))
        if published is None:
            raise SystemExit(f"tsa-10: no Table 23 row for {group}/{site_class}")
        if published.get("use_untreated"):
            crosswalk.append(
                {
                    "au_id": au_id,
                    "stratum_code": stratum,
                    "si_level": record.si_level,
                    "mean_vri_si": round(float(record.mean_si), 2) if pd.notna(record.mean_si) else None,
                    "adjusted_si": round(adjusted_si, 2),
                    "tsr_unit": published["unit"],
                    "site_class": site_class,
                    "use_untreated": True,
                    "reason": "published Table 23 directs cottonwood/low-site units to existing natural yield tables",
                }
            )
            continue
        composition = [
            (entry["species"], entry["species"], float(entry["percent"]))
            for entry in published["composition"]
        ]
        published_density = int(published["density"])
        density = min(published_density, 4444)
        densities = _split_density(density, [(code, pct) for _raw, code, pct in composition])
        row = _blank_row()
        _add_method(
            row,
            feature_id=au_id,
            bec_zone=str(record.stratum_code).split("_")[0],
            method=str(published["method"]).lower(),
            species=[code for _raw, code, _pct in composition],
            densities=densities,
            site_indexes={code: adjusted_si for _raw, code, _pct in composition},
            delay=float(published["regen_delay"]),
            oaf1=1.0 - float(published["oaf1_pct"]) / 100.0,
            oaf2=1.0 - float(published["oaf2_pct"]) / 100.0,
            genetic_worth=[0.0] * len(composition),
        )
        input_rows.append(row)
        crosswalk.append(
            {
                "au_id": au_id,
                "stratum_code": stratum,
                "si_level": record.si_level,
                "mean_vri_si": round(float(record.mean_si), 2) if pd.notna(record.mean_si) else None,
                "adjusted_si": round(adjusted_si, 2),
                "tsr_unit": published["unit"],
                "site_class": site_class,
                "composition": [{"species": code, "percent": pct} for _raw, code, pct in composition],
                "published_density": published_density,
                "density": density,
                "density_capped_to_model_max": density < published_density,
                "regen_delay": float(published["regen_delay"]),
                "method": published["method"],
                "oaf1": round(1.0 - float(published["oaf1_pct"]) / 100.0, 4),
                "oaf2": round(1.0 - float(published["oaf2_pct"]) / 100.0, 4),
                "genetic_worth": [0.0] * len(composition),
                "features": [[au_id, 1.0]],
                "feature_id": au_id,
            }
        )
    return input_rows, crosswalk


def build_tsa_14() -> tuple[list[Row], list[dict]]:
    assumptions = _load_json("tsa-14_tables21_22.json")
    regimes = {row["id"]: row for row in assumptions["rows"]}
    weights = assumptions["future_weights"]
    gw_map = assumptions["genetic_worth_pct_by_species"]
    site = _siteprod_species_by_au("tsa-14")
    aus = _au_frame("tsa-14")
    input_rows: list[Row] = []
    crosswalk: list[dict] = []
    for record in aus.itertuples(index=False):
        au_id = int(record.au_id)
        zone, token = str(record.stratum_code).split("_", 1)
        token = token.upper()
        if token in ("PLI", "PL", "PY"):
            group = "P"
        elif token in ("SX", "SE", "SW", "S"):
            group = "S"
        else:
            group = "B"
        fallback = float(record.mean_si) if pd.notna(record.mean_si) else 15.0
        features: list[list[object]] = []
        method_records: list[dict] = []
        for index, item in enumerate(weights[group], start=1):
            regime = regimes[item["regime"]]
            composition = [
                (entry["species"], entry["species"], float(entry["percent"]))
                for entry in regime["composition"]
            ]
            densities = _split_density(
                int(regime["density"]),
                [(code, pct) for _raw, code, pct in composition],
            )
            species = [code for _raw, code, _pct in composition]
            si_map = {
                code: _site_for_species(site, au_id, code, fallback)
                for code in species
            }
            planted = str(regime["method"]).lower().startswith("plant")
            gw = [float(gw_map.get(code, 0.0)) if planted else 0.0 for code in species]
            feature_id = au_id * 100 + index
            row = _blank_row()
            _add_method(
                row,
                feature_id=feature_id,
                bec_zone=zone,
                method="planted" if planted else "natural",
                species=species,
                densities=densities,
                site_indexes=si_map,
                delay=float(regime["regen_delay"]),
                oaf1=1.0 - float(regime["oaf1_pct"]) / 100.0,
                oaf2=1.0 - float(regime["oaf2_pct"]) / 100.0,
                genetic_worth=gw,
            )
            input_rows.append(row)
            features.append([feature_id, float(item["weight"])])
            method_records.append(
                {
                    "regime": regime["id"],
                    "composition_code": regime["composition_code"],
                    "weight": float(item["weight"]),
                    "density": int(regime["density"]),
                    "regen_delay": float(regime["regen_delay"]),
                    "method": regime["method"],
                    "oaf1": round(1.0 - float(regime["oaf1_pct"]) / 100.0, 4),
                    "oaf2": round(1.0 - float(regime["oaf2_pct"]) / 100.0, 4),
                    "genetic_worth": gw,
                    "species": species,
                    "densities": densities,
                    "feature_id": feature_id,
                }
            )
        crosswalk.append(
            {
                "au_id": au_id,
                "stratum_code": record.stratum_code,
                "si_level": record.si_level,
                "mean_vri_si": round(float(record.mean_si), 2) if pd.notna(record.mean_si) else None,
                "fallback_si": round(fallback, 2),
                "leading_group": group,
                "methods": method_records,
                "features": features,
            }
        )
    return input_rows, crosswalk


def build_tsa_15() -> tuple[list[Row], list[dict]]:
    assumptions = _load_json("tsa-15_documented_defaults.json")
    defaults = assumptions["defaults"]
    gw_map = assumptions["genetic_worth_pct_by_species"]
    site = _siteprod_species_by_au("tsa-15")
    aus = _au_frame("tsa-15")
    species_map = {
        "FDI": "Fdi", "FD": "Fdi", "PLI": "Pl", "PL": "Pl", "PY": "Py",
        "BL": "Bl", "B": "Bl", "SE": "Se", "SX": "Sw", "SW": "Sw", "SS": "Ss",
        "PA": "Pa", "LW": "Lw", "FDC": "Fdc",
    }
    input_rows: list[Row] = []
    crosswalk: list[dict] = []
    for record in aus.itertuples(index=False):
        au_id = int(record.au_id)
        zone, token = str(record.stratum_code).split("_", 1)
        code = species_map.get(token.upper())
        if code is None:
            raise SystemExit(f"tsa-15: no species mapping for stratum {record.stratum_code}")
        fallback = float(record.mean_si) if pd.notna(record.mean_si) else 10.0
        si = _site_for_species(site, au_id, code, fallback)
        gw = float(gw_map.get(code, 0.0))
        row = _blank_row()
        _add_method(
            row,
            feature_id=au_id,
            bec_zone=zone,
            method=str(defaults["method"]),
            species=[code],
            densities=[int(defaults["planting_density"])],
            site_indexes={code: si},
            delay=float(defaults["regen_delay"]),
            oaf1=float(defaults["oaf1"]),
            oaf2=float(defaults["oaf2"]),
            genetic_worth=[gw],
        )
        input_rows.append(row)
        crosswalk.append(
            {
                "au_id": au_id,
                "stratum_code": record.stratum_code,
                "si_level": record.si_level,
                "mean_vri_si": round(float(record.mean_si), 2) if pd.notna(record.mean_si) else None,
                "siteprod_si": round(si, 2),
                "species": code,
                "density": int(defaults["planting_density"]),
                "regen_delay": float(defaults["regen_delay"]),
                "oaf1": float(defaults["oaf1"]),
                "oaf2": float(defaults["oaf2"]),
                "genetic_worth": gw,
                "minimum_harvest_age": int(
                    assumptions["minimum_harvest_age"]["Pine"]
                    if code == "Pl"
                    else assumptions["minimum_harvest_age"]["Non-pine"]
                ),
                "features": [[au_id, 1.0]],
                "feature_id": au_id,
            }
        )
    return input_rows, crosswalk


def build_tsa_20() -> tuple[list[Row], list[dict]]:
    assumptions = _load_json("tsa-20_table16.json")
    by_leading = assumptions["rows_by_leading"]
    gw_map = assumptions["genetic_worth_pct_by_species"]
    site = _siteprod_species_by_au("tsa-20")
    aus = _au_frame("tsa-20")
    group_of = {
        "SX": "spruce", "SW": "spruce", "SE": "spruce", "S": "spruce",
        "PLI": "pine", "PL": "pine", "PY": "pine",
        "BL": "balsam", "BA": "balsam", "B": "balsam",
        "AT": "spruce", "AC": "spruce", "EP": "spruce",
    }
    input_rows: list[Row] = []
    crosswalk: list[dict] = []
    for record in aus.itertuples(index=False):
        au_id = int(record.au_id)
        zone, token = str(record.stratum_code).split("_", 1)
        group = group_of.get(token.upper())
        if group is None:
            raise SystemExit(f"tsa-20: no leading-group mapping for {record.stratum_code}")
        fallback = float(record.mean_si) if pd.notna(record.mean_si) else 10.0
        features: list[list[object]] = []
        method_records: list[dict] = []
        for index, item in enumerate(by_leading[group], start=1):
            composition = [
                (entry["species"], entry["species"], float(entry["percent"]))
                for entry in item["composition"]
            ]
            densities = _split_density(
                int(item["density"]),
                [(code, pct) for _raw, code, pct in composition],
            )
            species = [code for _raw, code, _pct in composition]
            si_map = {
                code: _site_for_species(site, au_id, code, fallback)
                for code in species
            }
            gw = [float(gw_map.get(code, 0.0)) for code in species]
            feature_id = au_id * 100 + index
            row = _blank_row()
            _add_method(
                row,
                feature_id=feature_id,
                bec_zone=zone,
                method=str(item["method"]).lower(),
                species=species,
                densities=densities,
                site_indexes=si_map,
                delay=float(item["regen_delay"]),
                oaf1=1.0 - float(item["oaf1_pct"]) / 100.0,
                oaf2=1.0 - float(item["oaf2_pct"]) / 100.0,
                genetic_worth=gw,
            )
            input_rows.append(row)
            fraction = float(item["weight_pct"]) / 100.0
            features.append([feature_id, fraction])
            method_records.append(
                {
                    "composition_code": item["composition_code"],
                    "weight": fraction,
                    "density": int(item["density"]),
                    "regen_delay": float(item["regen_delay"]),
                    "method": item["method"],
                    "oaf1": round(1.0 - float(item["oaf1_pct"]) / 100.0, 4),
                    "oaf2": round(1.0 - float(item["oaf2_pct"]) / 100.0, 4),
                    "genetic_worth": gw,
                    "species": species,
                    "densities": densities,
                    "feature_id": feature_id,
                }
            )
        crosswalk.append(
            {
                "au_id": au_id,
                "stratum_code": record.stratum_code,
                "si_level": record.si_level,
                "mean_vri_si": round(float(record.mean_si), 2) if pd.notna(record.mean_si) else None,
                "siteprod_fallback_si": round(fallback, 2),
                "leading_group": group,
                "methods": method_records,
                "features": features,
            }
        )
    return input_rows, crosswalk


def build_tsa_27() -> tuple[list[Row], list[dict]]:
    assumptions = _load_json("tsa-27_table32.json")
    rows = assumptions["rows"]
    gw_map = assumptions["genetic_worth_pct_by_species"]
    aus = _au_frame("tsa-27")
    by_group: dict[str, list[dict]] = {}
    for row in rows:
        by_group.setdefault(row["group"], []).append(row)
    for group_rows in by_group.values():
        group_rows.sort(
            key=lambda row: sum(row["published_site_index_values"]) / len(row["published_site_index_values"])
        )
    group_of = {
        "FDI": "fdi", "FD": "fdi",
        "CW": "cw",
        "HW": "hw", "HM": "hw",
        "SX": "spruce_mixed",
        "BL": "balsam_spruce", "SE": "balsam_spruce",
    }
    rank_of = {"L": 0, "M": 1, "H": 2}
    input_rows: list[Row] = []
    crosswalk: list[dict] = []
    for record in aus.itertuples(index=False):
        au_id = int(record.au_id)
        zone, token = str(record.stratum_code).split("_", 1)
        group = group_of.get(token.upper())
        if group is None:
            raise SystemExit(f"tsa-27: no group mapping for stratum {record.stratum_code}")
        candidates = by_group[group]
        rank = rank_of.get(str(record.si_level), 1)
        pick = candidates[min(rank, len(candidates) - 1)]
        composition = [
            (entry["species"], entry["species"], float(entry["percent"]))
            for entry in pick["composition"]
        ]
        densities = _split_density(
            int(pick["density"]),
            [(code, pct) for _raw, code, pct in composition],
        )
        species = [code for _raw, code, _pct in composition]
        si = float(sum(pick["published_site_index_values"]) / len(pick["published_site_index_values"]))
        gw = [float(gw_map.get(code, 0.0)) for code in species]
        row = _blank_row()
        _add_method(
            row,
            feature_id=au_id,
            bec_zone=zone,
            method=str(pick["method"]).lower(),
            species=species,
            densities=densities,
            site_indexes={code: si for code in species},
            delay=float(pick["regen_delay"]),
            oaf1=1.0 - float(pick["oaf1_pct"]) / 100.0,
            oaf2=1.0 - float(pick["oaf2_pct"]) / 100.0,
            genetic_worth=gw,
        )
        input_rows.append(row)
        crosswalk.append(
            {
                "au_id": au_id,
                "stratum_code": record.stratum_code,
                "si_level": record.si_level,
                "mean_vri_si": round(float(record.mean_si), 2) if pd.notna(record.mean_si) else None,
                "tsr_group": group,
                "tsr_future_au": pick["future_au"],
                "tsr_description": pick["description"],
                "published_site_index_values": pick["published_site_index_values"],
                "tsr_si": round(si, 2),
                "composition": [{"species": code, "percent": pct} for _raw, code, pct in composition],
                "density": int(pick["density"]),
                "regen_delay": float(pick["regen_delay"]),
                "oaf1": round(1.0 - float(pick["oaf1_pct"]) / 100.0, 4),
                "oaf2": round(1.0 - float(pick["oaf2_pct"]) / 100.0, 4),
                "genetic_worth": gw,
                "minimum_harvest_age": int(pick["managed_minimum_harvest_age"]),
                "features": [[au_id, 1.0]],
                "feature_id": au_id,
            }
        )
    return input_rows, crosswalk


def build_tsa_31() -> tuple[list[Row], list[dict]]:
    assumptions = _load_json("tsa-31_table17.json")
    rows_by_unit = {row["unit"]: row for row in assumptions["rows"]}
    code_map = {
        "FDC": "Fdc", "CW": "Cw", "HW": "Hw", "BA": "Ba", "SX": "Sx",
        "YC": "Yc", "HM": "Hm",
    }
    aus = _au_frame("tsa-31")
    input_rows: list[Row] = []
    crosswalk: list[dict] = []
    for record in aus.itertuples(index=False):
        au_id = int(record.au_id)
        stratum = str(record.stratum_code)
        zone, token = stratum.split("_", 1)
        token = token.upper()
        special_unk_sx = au_id == 3103007 or (stratum == "MH_B" and str(record.si_level) == "H")
        if special_unk_sx:
            unit = "Cw/SX Good/Medium"
        elif token in ("FDC", "FD"):
            rating = {"L": "Poor", "M": "Medium", "H": "Good"}[str(record.si_level)]
            unit = f"FD {rating}"
        elif token == "CW":
            unit = "Cw/Sx Poor" if str(record.si_level) == "L" else "Cw/SX Good/Medium"
        else:
            rating = {"L": "Poor", "M": "Medium", "H": "Good"}[str(record.si_level)]
            unit = f"Hw/Ba {rating}"
        pick = rows_by_unit.get(unit)
        if pick is None:
            raise SystemExit(f"tsa-31: no Table 17 row for {unit}")
        expanded: list[tuple[str, float]] = []
        for raw_code, percent in pick["composition"].items():
            parts = str(raw_code).split("/")
            share = float(percent) / len(parts)
            for part in parts:
                code = code_map.get(part.upper())
                if code is None:
                    raise SystemExit(f"tsa-31: unknown species code {part!r} in {unit}")
                expanded.append((code, share))
        merged: dict[str, float] = {}
        for code, percent in expanded:
            merged[code] = merged.get(code, 0.0) + percent
        composition = [
            (code, code, percent) for code, percent in sorted(merged.items(), key=lambda item: (-item[1], item[0]))
        ]
        if len(composition) > 5:
            raise SystemExit(f"tsa-31: more than five species in {unit}")
        densities = _split_density(
            int(pick["total_density"]),
            [(code, pct) for _raw, code, pct in composition],
        )
        species = [code for _raw, code, _pct in composition]
        si = float(pick["site_index"])
        row = _blank_row()
        _add_method(
            row,
            feature_id=au_id,
            bec_zone=zone,
            method="planted",
            species=species,
            densities=densities,
            site_indexes={code: si for code in species},
            delay=float(pick["regen_delay"]),
            oaf1=0.85,
            oaf2=0.95,
            genetic_worth=[0.0] * len(species),
        )
        input_rows.append(row)
        crosswalk.append(
            {
                "au_id": au_id,
                "stratum_code": stratum,
                "si_level": record.si_level,
                "mean_vri_si": round(float(record.mean_si), 2) if pd.notna(record.mean_si) else None,
                "tsr_unit": unit,
                "special_unk_sx_mapping": bool(special_unk_sx),
                "published_site_index": si,
                "composition": [{"species": code, "percent": pct} for _raw, code, pct in composition],
                "density": int(pick["total_density"]),
                "regen_delay": float(pick["regen_delay"]),
                "oaf1": 0.85,
                "oaf2": 0.95,
                "genetic_worth": [0.0] * len(species),
                "features": [[au_id, 1.0]],
                "feature_id": au_id,
            }
        )
    return input_rows, crosswalk


def build_tsa_38() -> tuple[list[Row], list[dict]]:
    assumptions = _load_json("tsa-38_table27.json")
    rows = assumptions["rows"]
    by_key = {(row["zone"], row["leading"], row["rating"]): row for row in rows}
    gw_map = assumptions["genetic_worth_pct_future_effective"]
    rating_thresholds = assumptions["growth_rating_site_index"]
    site = _siteprod_species_by_au("tsa-38")
    aus = _au_frame("tsa-38")
    species_map = {"Cy": "Yc", "B": "Ba"}
    rating_code = {"good": "G", "medium": "M", "poor": "P"}
    input_rows: list[Row] = []
    crosswalk: list[dict] = []
    for record in aus.itertuples(index=False):
        au_id = int(record.au_id)
        stratum = str(record.stratum_code)
        zone_name, token = stratum.split("_", 1)
        token = token.upper()
        if zone_name.upper() == "CDF":
            zone = "East"
        elif stratum == "CWH_YC":
            zone = "Clayoquot"
        else:
            zone = "West"
        if token in ("FDC", "FD"):
            leading = "Douglas-fir"
            lead_code = "Fd"
            threshold_key = "douglas_fir"
        elif token in ("CW", "YC"):
            leading = "Cedar"
            lead_code = "Cw" if token == "CW" else "Yc"
            threshold_key = "cedar"
        elif token in ("HW", "BA", "B"):
            leading = "Hemlock/Balsam"
            lead_code = "Hw" if token == "HW" else "Ba"
            threshold_key = "hemlock_balsam"
        else:
            raise SystemExit(f"tsa-38: no leading-species mapping for {stratum}")
        fallback = float(record.mean_si) if pd.notna(record.mean_si) else 15.0
        lead_si = _site_for_species(site, au_id, lead_code, fallback)
        thresholds = rating_thresholds[threshold_key]
        rating_class = _site_class(
            lead_si,
            {
                key: thresholds[key]
                for key in ("good", "medium", "poor")
                if key in thresholds
            },
        )
        rating = rating_code[rating_class]
        pick = by_key.get((zone, leading, rating))
        if pick is None:
            raise SystemExit(f"tsa-38: no Table 27 row for {zone}/{leading}/{rating}")
        merged: dict[str, float] = {}
        for entry in pick["composition"]:
            raw = str(entry["species"])
            code = species_map.get(raw, raw)
            merged[code] = merged.get(code, 0.0) + float(entry["percent"])
        total_pct = sum(merged.values())
        composition = []
        for code, percent in merged.items():
            normalized = percent * 100.0 / total_pct
            composition.append((code, code, normalized))
        composition.sort(key=lambda item: (-item[2], item[1]))
        top, dropped = _top_five(composition)
        densities = _split_density(
            int(pick["density"]),
            [(code, pct) for _raw, code, pct in top],
        )
        species = [code for _raw, code, _pct in top]
        si_map = {
            code: _site_for_species(site, au_id, code, fallback)
            for code in species
        }
        gw = [float(gw_map.get(code, 0.0)) for code in species]
        row = _blank_row()
        _add_method(
            row,
            feature_id=au_id,
            bec_zone=zone_name,
            method=str(pick["method"]).lower(),
            species=species,
            densities=densities,
            site_indexes=si_map,
            delay=float(pick["regen_delay"]),
            oaf1=1.0 - float(pick["oaf1_pct"]) / 100.0,
            oaf2=1.0 - float(pick["oaf2_pct"]) / 100.0,
            genetic_worth=gw,
        )
        input_rows.append(row)
        crosswalk.append(
            {
                "au_id": au_id,
                "stratum_code": stratum,
                "si_level": record.si_level,
                "mean_vri_si": round(float(record.mean_si), 2) if pd.notna(record.mean_si) else None,
                "zone": zone,
                "leading_species_group": leading,
                "rating": rating,
                "rating_siteprod_si": round(lead_si, 2),
                "composition_code": pick["composition_code"],
                "composition": [{"species": code, "percent": round(pct, 4)} for _raw, code, pct in top],
                "dropped_minor_species": dropped,
                "density": int(pick["density"]),
                "regen_delay": float(pick["regen_delay"]),
                "method": pick["method"],
                "oaf1": round(1.0 - float(pick["oaf1_pct"]) / 100.0, 4),
                "oaf2": round(1.0 - float(pick["oaf2_pct"]) / 100.0, 4),
                "genetic_worth": gw,
                "features": [[au_id, 1.0]],
                "feature_id": au_id,
            }
        )
    return input_rows, crosswalk


def build_tsa_43() -> tuple[list[Row], list[dict]]:
    assumptions = _load_json("tsa-43_table_a9.json")
    managed_units = assumptions["managed_analysis_units"]
    managed_rows: dict[str, dict] = {}
    for row in assumptions["rows"]:
        for unit in row["units"]:
            if str(unit) in managed_units:
                managed_rows[str(unit)] = row
    for unit in managed_units:
        if unit not in managed_rows:
            raise SystemExit(f"tsa-43: missing managed unit {unit}")
    gw_map = assumptions["genetic_worth_pct_by_species"]
    aus = _au_frame("tsa-43")
    input_rows: list[Row] = []
    crosswalk: list[dict] = []
    for record in aus.itertuples(index=False):
        au_id = int(record.au_id)
        zone, token = str(record.stratum_code).split("_", 1)
        token = token.upper()
        mean_si = float(record.mean_si) if pd.notna(record.mean_si) else 10.0
        if token in ("HW", "HM"):
            unit = "201" if mean_si < 16.0 else "203"
        elif token in ("BL", "B", "BA"):
            unit = "205" if mean_si < 16.0 else "207"
        else:
            unit = "205" if mean_si < 16.0 else "207"
        pick = managed_rows[unit]
        composition = [
            (entry["species"], entry["species"], float(entry["percent"]))
            for entry in pick["composition_species"]
        ]
        densities = _split_density(
            int(pick["initial_density"]),
            [(code, pct) for _raw, code, pct in composition],
        )
        species = [code for _raw, code, _pct in composition]
        gw = [float(gw_map.get(code, 0.0)) for code in species]
        row = _blank_row()
        _add_method(
            row,
            feature_id=au_id,
            bec_zone=zone,
            method=str(pick["method"]).lower(),
            species=species,
            densities=densities,
            site_indexes={code: mean_si for code in species},
            delay=float(pick["regen_delay"]),
            oaf1=1.0 - float(pick["oaf1_pct"]) / 100.0,
            oaf2=1.0 - float(pick["oaf2_pct"]) / 100.0,
            genetic_worth=gw,
        )
        input_rows.append(row)
        crosswalk.append(
            {
                "au_id": au_id,
                "stratum_code": record.stratum_code,
                "si_level": record.si_level,
                "mean_vri_si": round(mean_si, 2),
                "tsr_managed_unit": unit,
                "tsr_unit": pick["name"],
                "free_growing_density": pick["free_growing_density"],
                "composition": [{"species": code, "percent": pct} for _raw, code, pct in composition],
                "density": int(pick["initial_density"]),
                "regen_delay": int(pick["regen_delay"]),
                "method": pick["method"],
                "oaf1": round(1.0 - float(pick["oaf1_pct"]) / 100.0, 4),
                "oaf2": round(1.0 - float(pick["oaf2_pct"]) / 100.0, 4),
                "genetic_worth": gw,
                "features": [[au_id, 1.0]],
                "feature_id": au_id,
            }
        )
    return input_rows, crosswalk


BUILDERS: dict[str, Callable[[], tuple[list[Row], list[dict]]]] = {
    "build_tsa_02": build_tsa_02,
    "build_tsa_04": build_tsa_04,
    "build_tsa_10": build_tsa_10,
    "build_tsa_14": build_tsa_14,
    "build_tsa_15": build_tsa_15,
    "build_tsa_17": build_tsa_17,
    "build_tsa_20": build_tsa_20,
    "build_tsa_22": build_tsa_22,
    "build_tsa_25": build_tsa_25,
    "build_tsa_27": build_tsa_27,
    "build_tsa_30": build_tsa_30,
    "build_tsa_31": build_tsa_31,
    "build_tsa_38": build_tsa_38,
    "build_tsa_43": build_tsa_43,
}


def _write_input(path: Path, rows: list[Row]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)


def _volume_table(output_csv: Path) -> dict[int, dict[int, float]]:
    frame = pd.read_csv(output_csv)
    result: dict[int, dict[int, float]] = {}
    for row in frame.to_dict(orient="records"):
        feature_id = int(row["feature_id"])
        volumes: dict[int, float] = {}
        for age in AGES:
            con = row.get(f"MVcon_{age}", 0.0)
            dec = row.get(f"MVdec_{age}", 0.0)
            con = 0.0 if pd.isna(con) else float(con)
            dec = 0.0 if pd.isna(dec) else float(dec)
            volumes[age] = con + dec
        result[feature_id] = volumes
    return result


def _aggregate_curves(
    crosswalk: list[dict], volumes: dict[int, dict[int, float]]
) -> dict[int, dict[int, float]]:
    curves: dict[int, dict[int, float]] = {}
    for item in crosswalk:
        if item.get("use_untreated"):
            continue
        au_id = int(item["au_id"])
        if "features" in item:
            features = [(int(fid), float(fraction)) for fid, fraction in item["features"]]
        else:
            features = [(int(item["feature_id"]), 1.0)]
        total = sum(fraction for _fid, fraction in features)
        if abs(total - 1.0) > 1e-6:
            raise SystemExit(f"{au_id}: method fractions sum to {total}, expected 1")
        curve = {age: 0.0 for age in AGES}
        for feature_id, fraction in features:
            if feature_id not in volumes:
                raise SystemExit(f"BTC output is missing feature {feature_id} for AU {au_id}")
            for age in AGES:
                curve[age] += fraction * volumes[feature_id][age]
        curves[au_id] = curve
    return curves


def _base_bundle(slug: str) -> Path:
    instance_base = INSTANCES / slug / "provenance" / "model_input_bundle"
    if (instance_base / "au_table.csv").is_file():
        return instance_base
    return BUILDS / slug / "data" / "model_input_bundle"


def _untreated_curves(slug: str, crosswalk: list[dict]) -> dict[int, dict[int, float]]:
    requested = {int(item["au_id"]) for item in crosswalk if item.get("use_untreated")}
    if not requested:
        return {}
    base = _base_bundle(slug)
    au = pd.read_csv(base / "au_table.csv")
    points = pd.read_csv(base / "curve_points_table.csv")
    curves: dict[int, dict[int, float]] = {}
    for row in au.itertuples(index=False):
        au_id = int(row.au_id)
        if au_id not in requested:
            continue
        curve_id = int(row.untreated_curve_id)
        frame = points[points["curve_id"] == curve_id].sort_values("x")
        if frame.empty:
            raise SystemExit(f"{slug}: base bundle has no untreated curve {curve_id} for AU {au_id}")
        curves[au_id] = {
            age: float(np.interp(age, frame["x"].to_numpy(dtype=float), frame["y"].to_numpy(dtype=float)))
            for age in AGES
        }
    missing = requested - set(curves)
    if missing:
        raise SystemExit(f"{slug}: base bundle is missing untreated curves for {sorted(missing)}")
    return curves


def _install_bundle(slug: str, curves: dict[int, dict[int, float]]) -> dict[str, object]:
    lane = BUILDS / slug
    base = _base_bundle(slug)
    if not (base / "au_table.csv").is_file():
        raise SystemExit(f"{slug}: missing base model-input bundle at {base}")
    au = pd.read_csv(base / "au_table.csv")
    points = pd.read_csv(base / "curve_points_table.csv")
    treated_ids = {int(value) for value in au["treated_curve_id"]}
    kept = points[~points["curve_id"].astype(int).isin(treated_ids)].copy()
    replacement_rows = []
    for record in au.itertuples(index=False):
        au_id = int(record.au_id)
        if au_id not in curves:
            raise SystemExit(f"{slug}: no rebuilt curve for AU {au_id}")
        curve = curves[au_id]
        curve_id = int(record.treated_curve_id)
        for age in AGES:
            replacement_rows.append({"curve_id": curve_id, "x": age, "y": round(curve[age], 3)})
    merged = pd.concat([kept[["curve_id", "x", "y"]], pd.DataFrame(replacement_rows)], ignore_index=True)
    merged = merged.sort_values(["curve_id", "x"]).reset_index(drop=True)

    canonical = INSTANCES / slug / "provenance" / "model_input_bundle_tsr"
    if canonical.exists():
        shutil.rmtree(canonical)
    canonical.mkdir(parents=True, exist_ok=True)
    for name in ("au_table.csv", "curve_table.csv"):
        shutil.copy2(base / name, canonical / name)
    merged.to_csv(canonical / "curve_points_table.csv", index=False)

    mirror = lane / "data" / "model_input_bundle_tsr"
    if mirror.exists():
        shutil.rmtree(mirror)
    mirror.mkdir(parents=True, exist_ok=True)
    for name in ("au_table.csv", "curve_table.csv", "curve_points_table.csv"):
        shutil.copy2(canonical / name, mirror / name)
    return {
        "canonical_bundle": str(canonical.relative_to(WORKSPACE)),
        "mirror_bundle": str(mirror.relative_to(WORKSPACE)),
        "analysis_units": int(len(au)),
        "max_curve_y": round(float(merged["y"].max()), 1),
        "curve_points_sha256": contracts.source_digest("bundle", canonical),
    }


def rebuild(slug: str, *, dry_run: bool = False, btc_install: Path | None = None, timeout: float = 180.0) -> dict[str, object]:
    try:
        contract = contracts.load_contract(slug)
    except (FileNotFoundError, ValueError) as exc:
        raise SystemExit(str(exc)) from exc
    declaration = contract["canonical"].get("regeneration_rebuild")
    if not isinstance(declaration, dict) or not declaration.get("builder"):
        raise SystemExit(f"{slug}: contract has no regeneration_rebuild declaration; refusing generic curve rebuild")
    builder_name = str(declaration["builder"])
    if builder_name not in BUILDERS:
        raise SystemExit(f"{slug}: contract declares unknown regeneration builder {builder_name!r}")
    rows, crosswalk = BUILDERS[builder_name]()
    lane = BUILDS / slug
    input_path = lane / "data" / f"03_input_{slug}_tsr_regeneration.csv"
    _write_input(input_path, rows)
    summary: dict[str, object] = {
        "slug": slug,
        "builder": builder_name,
        "assumptions_file": declaration.get("assumptions_file"),
        "input": str(input_path.relative_to(WORKSPACE)),
        "features": len(rows),
        "analysis_units": len(crosswalk),
    }
    if dry_run:
        summary["crosswalk"] = crosswalk
        summary["dry_run"] = True
        return summary

    install_env = btc_install or (Path(os.environ["FEMIC_BTC_INSTALL"]) if os.environ.get("FEMIC_BTC_INSTALL") else None)
    if install_env is None:
        raise SystemExit("set FEMIC_BTC_INSTALL or pass --btc-install to the BatchTIPSY install directory")
    wineprefix = os.environ.get("FEMIC_BTC_WINEPREFIX")
    if not wineprefix:
        raise SystemExit("set FEMIC_BTC_WINEPREFIX to the scratch Wine prefix")
    display = os.environ.get("FEMIC_BTC_DISPLAY", ":99")
    from femic.pipeline.tipsy import run_btc_cli
    from fresh_tipsy.btc import read_btc_output, validate_btc_output

    outdir = INSTANCES / slug / "provenance" / "tsr_regeneration"
    outdir.mkdir(parents=True, exist_ok=True)
    shutil.copy2(input_path, outdir / input_path.name)
    output_csv = outdir / "04_output_tsr_regeneration.csv"
    error_csv = outdir / "04_error_tsr_regeneration.csv"
    with tempfile.TemporaryDirectory(prefix=f"tsr-regen-{slug}-") as scratch_dir:
        result = run_btc_cli(
            input_csv=input_path,
            mode="TSR",
            output_csv=output_csv,
            error_csv=error_csv,
            executable_path=install_env / "tipsybtc-wine.sh",
            report_template=install_env / "TimberSupply.rpt",
            copy_install=True,
            scratch_root=Path(scratch_dir) / "scratch",
            log_dir=Path(scratch_dir) / "logs",
            run_id=f"tsr_regen_{slug}",
            timeout_seconds=timeout,
            env={"FEMIC_BTC_WINEPREFIX": wineprefix, "FEMIC_BTC_DISPLAY": display},
        )
    if result.exit_code != 0 or not output_csv.is_file():
        raise SystemExit(f"{slug}: BatchTIPSY failed with exit code {result.exit_code}")
    output_rows = read_btc_output(output_csv)
    error_rows = read_btc_output(error_csv) if error_csv.is_file() else []
    validate_btc_output(output_rows, error_rows=error_rows, ages=AGES)
    volumes = _volume_table(output_csv)
    curves = _aggregate_curves(crosswalk, volumes)
    curves.update(_untreated_curves(slug, crosswalk))
    installed = _install_bundle(slug, curves)
    summary.update(
        {
            "btc_exit_code": result.exit_code,
            "btc_duration_sec": result.duration_sec,
            "output": str(output_csv.relative_to(WORKSPACE)),
            "error_rows": len(error_rows),
            "max_curve_y": installed["max_curve_y"],
            "canonical_bundle": installed["canonical_bundle"],
            "mirror_bundle": installed["mirror_bundle"],
            "curve_points_sha256": installed["curve_points_sha256"],
        }
    )
    (outdir / "crosswalk.json").write_text(json.dumps(crosswalk, indent=2) + "\n", encoding="utf-8")
    (outdir / "rebuild_summary.json").write_text(json.dumps(summary, indent=2) + "\n", encoding="utf-8")
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--slug", required=True)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--btc-install", type=Path, default=None)
    parser.add_argument("--timeout", type=float, default=180.0)
    args = parser.parse_args()
    payload = rebuild(args.slug, dry_run=args.dry_run, btc_install=args.btc_install, timeout=args.timeout)
    if args.dry_run:
        printable = {key: value for key, value in payload.items() if key != "crosswalk"}
        printable["crosswalk_entries"] = len(payload["crosswalk"])  # type: ignore[arg-type]
        print(json.dumps(printable, indent=2))
    else:
        print(json.dumps(payload, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
