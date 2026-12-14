#!/usr/bin/env python3
"""Build the portal processing-facility layer from the CLEWs national archive.

The mill **specifications** come from the national FCM archive in
``clews-c2070-fresh``: facility classes, processing lines, infeed capacities,
products, and operating costs.  The British Columbia subset is geocoded against
the current BC Timber Processing Facilities layer (BCGW
``GSR_TMBR_PRCSSING_FAC_SV``), which supplies coordinates and a current
operating status.

Crosswalk policy
----------------
1. ``exact_mill_id``: the numeric part of the CLEWs code (``BC-SAW-418``) is a
   current BC ``MILL_ID``.  Fourteen BC facilities match this way.
2. ``class_capacity_rank_proxy``: remaining CLEWs facilities are paired with
   current BC facilities of the same class, in descending capacity order.  This
   preserves the provincial size distribution but is a documented proxy, not a
   name match.
3. Facilities with no current BC counterpart are left unplaced.

Capacities are the sum of the archive's processing-line infeed rates.  Sawmill
capacity is log m3/y; pulp capacity is woodchip bdmt/y; pellet/bioenergy
capacity is residue odt/y.  The units are kept explicit rather than converted
silently.

Outputs
-------
``data/supply_chain/facilities/clews_bc_facility_specs.csv``
``data/supply_chain/facilities/clews_bc_processing_lines.csv``
``data/supply_chain/facilities/facility_crosswalk.csv``
``data/supply_chain/facilities/facility_layer_summary.json``
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
def clews_root() -> Path:
    """Return the CLEWs project directory, which lives outside this repository."""

    root = os.environ.get("CLEWS_ROOT")
    if not root:
        raise SystemExit(
            "set CLEWS_ROOT to the CLEWs project directory; it is not part of this "
            "repository and is not derived from it"
        )
    return Path(root)
OUT = ROOT / "data/supply_chain/facilities"
BC_FACILITIES = OUT / "bc_processing_facilities.csv"

CLASS_PRODUCT_CODES = {
    "SAW": {"LBR", "LGH", "SS", "CHP"},
    "PLY": {"PLY", "VNR"},
    "PAP": {"PLP", "PPR"},
    "PEL": {"PLT"},
    "BIO": {"PLE"},
    "OSB": {"OSB"},
}


def _numeric(series: pd.Series) -> pd.Series:
    """Return a numeric copy of a possibly text column."""
    return pd.to_numeric(series, errors="coerce")


def _facility_specs(lines: pd.DataFrame, facilities: pd.DataFrame) -> pd.DataFrame:
    """Aggregate processing lines into one row per facility.

    Parameters
    ----------
    lines : pandas.DataFrame
        BC processing lines from the CLEWs archive.
    facilities : pandas.DataFrame
        Facility class table from the CLEWs archive.

    Returns
    -------
    pandas.DataFrame
        Facility class, products, feedstocks, line count, capacity by unit, and
        mean operating cost.
    """
    classes = facilities.set_index("facility")["facility_class"]
    rows: list[dict[str, object]] = []
    for facility, group in lines.groupby("facility", sort=True):
        row: dict[str, object] = {
            "facility": facility,
            "facility_class": classes.get(facility),
            "products": ";".join(sorted(group["primary_product"].dropna().unique())),
            "feedstocks": ";".join(sorted(group["feedstock"].dropna().unique())),
            "lines": int(len(group)),
            "log_infeed_m3_y": float(group.loc[group["infeed_unit"] == "m3/y", "infeed_rate"].sum()),
            "chip_infeed_bdmt_y": float(
                group.loc[group["infeed_unit"] == "bdmt/y", "infeed_rate"].sum()
            ),
            "residue_infeed_odt_y": float(
                group.loc[group["infeed_unit"] == "odt/y", "infeed_rate"].sum()
            ),
            "op_cost_unit": (
                group["operating_cost_unit"].mode().iloc[0]
                if not group["operating_cost_unit"].mode().empty
                else None
            ),
            "op_cost_mean": float(group["operating_cost"].mean()),
        }
        rows.append(row)
    return pd.DataFrame(rows)


def _current_facilities(path: Path) -> pd.DataFrame:
    """Load and deduplicate the current BC processing-facility layer.

    Parameters
    ----------
    path : Path
        CSV written from the BCGW layer.

    Returns
    -------
    pandas.DataFrame
        One row per ``MILL_ID`` with its company, locality, coordinates,
        product codes, and maximum reported board-foot capacity.
    """
    frame = pd.read_csv(path)
    frame["MILL_ID"] = _numeric(frame["MILL_ID"])
    frame["EST_AN_CAP_MLN_BOARD_FT"] = _numeric(frame["EST_AN_CAP_MLN_BOARD_FT"]).fillna(0.0)
    grouped = (
        frame.groupby("MILL_ID", dropna=True)
        .agg(
            {
                "COMPANY_NAME": "first",
                "LOCALITY": "first",
                "LATITUDE": "first",
                "LONGITUDE": "first",
                "PRODUCT_CODE": lambda values: ";".join(sorted(set(values.dropna()))),
                "EST_AN_CAP_MLN_BOARD_FT": "max",
            }
        )
        .reset_index()
    )
    return grouped


def _crosswalk(specs: pd.DataFrame, current: pd.DataFrame) -> pd.DataFrame:
    """Attach a current BC location to each CLEWs facility.

    Parameters
    ----------
    specs : pandas.DataFrame
        Facility specs.
    current : pandas.DataFrame
        Deduplicated current BC facilities.

    Returns
    -------
    pandas.DataFrame
        Specs with ``lat``, ``lon``, ``bc_mill_id``, ``bc_company``,
        ``bc_locality``, and ``match_method``.
    """
    specs = specs.copy()
    specs["numeric_id"] = specs["facility"].str.extract(r"BC-[A-Z]+-(\d+)").astype(float)
    exact = specs.merge(
        current[["MILL_ID", "LATITUDE", "LONGITUDE", "COMPANY_NAME", "LOCALITY"]],
        left_on="numeric_id",
        right_on="MILL_ID",
        how="left",
    )
    exact["match_method"] = np.where(exact["MILL_ID"].notna(), "exact_mill_id", "")
    for column, source in (
        ("lat", "LATITUDE"),
        ("lon", "LONGITUDE"),
        ("bc_mill_id", "MILL_ID"),
        ("bc_company", "COMPANY_NAME"),
        ("bc_locality", "LOCALITY"),
    ):
        exact[column] = exact[source]
    exact = exact.drop(columns=["LATITUDE", "LONGITUDE", "COMPANY_NAME", "LOCALITY", "MILL_ID"])

    for facility_class, product_codes in CLASS_PRODUCT_CODES.items():
        pending = exact[
            (exact["facility_class"] == facility_class) & (exact["match_method"] == "")
        ].copy()
        candidates = current[
            current["PRODUCT_CODE"].apply(
                lambda value: bool(set(str(value).split(";")) & product_codes)
            )
        ].copy()
        if pending.empty or candidates.empty:
            continue
        capacity_column = (
            "chip_infeed_bdmt_y" if facility_class == "PAP" else "log_infeed_m3_y"
        )
        pending = pending.sort_values(capacity_column, ascending=False).reset_index()
        candidates = candidates.sort_values(
            "EST_AN_CAP_MLN_BOARD_FT", ascending=False
        ).reset_index(drop=True)
        used: set[float] = set()
        rank = 0
        for _, row in pending.iterrows():
            while rank < len(candidates) and candidates.iloc[rank]["MILL_ID"] in used:
                rank += 1
            if rank >= len(candidates):
                break
            candidate = candidates.iloc[rank]
            used.add(float(candidate["MILL_ID"]))
            exact.loc[row["index"], "lat"] = candidate["LATITUDE"]
            exact.loc[row["index"], "lon"] = candidate["LONGITUDE"]
            exact.loc[row["index"], "bc_mill_id"] = candidate["MILL_ID"]
            exact.loc[row["index"], "bc_company"] = candidate["COMPANY_NAME"]
            exact.loc[row["index"], "bc_locality"] = candidate["LOCALITY"]
            exact.loc[row["index"], "match_method"] = "class_capacity_rank_proxy"
            rank += 1

    exact["match_method"] = exact["match_method"].replace("", "unplaced")
    return exact


def main() -> int:
    """Build and write the facility layer.

    Returns
    -------
    int
        Process exit status.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--clews-root", type=Path, default=None)
    parser.add_argument("--out", type=Path, default=OUT)
    args = parser.parse_args()

    out = args.out
    out.mkdir(parents=True, exist_ok=True)
    archive = (args.clews_root or clews_root()) / "metadata/ffcm-archive/parsed"
    lines = pd.read_csv(archive / "processing_lines.csv")
    facilities = pd.read_csv(archive / "facilities.csv")
    bc_lines = lines[lines["facility"].str.startswith("BC-")].copy()
    specs = _facility_specs(bc_lines, facilities)
    current = _current_facilities(BC_FACILITIES)
    crosswalk = _crosswalk(specs, current)

    bc_lines.to_csv(out / "clews_bc_processing_lines.csv", index=False)
    crosswalk.to_csv(out / "clews_bc_facility_specs.csv", index=False)
    crosswalk[
        [
            "facility",
            "facility_class",
            "numeric_id",
            "bc_mill_id",
            "bc_company",
            "bc_locality",
            "match_method",
        ]
    ].to_csv(out / "facility_crosswalk.csv", index=False)

    summary = {
        "schema": "fresh.supply_chain.facility_layer.v1",
        "clews_root": str(args.clews_root),
        "bc_facilities": int(len(specs)),
        "bc_processing_lines": int(len(bc_lines)),
        "placed": int(crosswalk["lat"].notna().sum()),
        "unplaced": int(crosswalk["lat"].isna().sum()),
        "match_methods": {
            str(key): int(value) for key, value in crosswalk["match_method"].value_counts().items()
        },
        "facility_classes": {
            str(key): int(value)
            for key, value in crosswalk["facility_class"].value_counts().items()
        },
        "capacity_units": {
            "SAW": "log m3/y",
            "PAP": "woodchip bdmt/y",
            "PEL": "residue odt/y",
            "BIO": "residue odt/y",
            "PLY": "log m3/y",
            "OSB": "log m3/y",
            "NSP": "log m3/y",
        },
        "caveat": (
            "CLEWs is a legacy 2013 national archive. The 14 exact MILL_ID matches are "
            "direct; the remaining placements are a class/capacity-rank proxy against the "
            "current BC facility layer and are not name matches."
        ),
    }
    (out / "facility_layer_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
