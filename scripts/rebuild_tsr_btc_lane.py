#!/usr/bin/env python3
"""Rebuild one instance's BatchTIPSY lane through the ``fresh-tipsy`` API.

The lane rules live in ``fresh_tipsy.btc``: species codes must be ones the
``03_input`` template defines, every analysis unit must carry a site index from
a named source, merchantable volume is coniferous plus deciduous, and a run that
reports an error row or a feature without a curve is a failure. Nothing is
skipped.

This script is the portal-side driver: it supplies the analysis-unit data
(model universe, Provincial Site Productivity raster, parameter table), runs the
BatchTIPSY seam, and writes the bundle.

Usage:
    python scripts/rebuild_tsr_btc_lane.py --codes 12 13 41 43
    python scripts/rebuild_tsr_btc_lane.py --codes 30 --lane btc
    python scripts/rebuild_tsr_btc_lane.py --codes 12 --skip-btc
"""

from __future__ import annotations

import argparse
import json
from collections.abc import Sequence
from pathlib import Path

import numpy as np
import pandas as pd
from fresh_tipsy.btc import (
    AnalysisUnitContext,
    SiteIndexCandidate,
    prepare_btc_input,
    read_au_table,
    read_btc_input,
    read_btc_output,
    read_curve_points,
    read_vri_species,
    replace_treated_curves,
    treated_curve_points,
    validate_btc_output,
    write_btc_input,
    write_curve_points,
)

ROOT = Path(__file__).resolve().parents[1]
WORKSPACE = ROOT.parent
INSTANCES = WORKSPACE / "tsa-instances-consistent"
BUILDS = ROOT / "full-builds"
INSTALL = BUILDS / "tsa-07/tipsy_io/scratch/tsa07_one/btc_install"
AGES: tuple[int, ...] = tuple(range(0, 351, 10))

LANES: dict[str, dict[str, str]] = {
    "tsr": {
        "input": "provenance/03_input-tsa-{code}_tsr.csv",
        "fixed": "provenance/03_input-tsa-{code}_tsr_btc.csv",
        "report": "provenance/03_input-tsa-{code}_tsr_btc.json",
        "output": "provenance/04_output-tsa-{code}_tsr_btc.csv",
        "error": "provenance/04_error-tsa-{code}_tsr_btc.csv",
        "bundle_in": "provenance/model_input_bundle",
        "bundle_out": "provenance/model_input_bundle_tsr",
        "logs": "provenance/tipsy_logs",
        "root": "instance",
    },
    "btc": {
        "input": "data/03_input-{code}.csv",
        "fixed": "data/03_input-{code}_btc_fixed.csv",
        "report": "data/03_input-{code}_btc_fixed.json",
        "output": "data/04_output-tsa-{code}_btc.csv",
        "error": "data/04_error-tsa-{code}_btc.csv",
        "bundle_in": "data/model_input_bundle",
        "bundle_out": "data/model_input_bundle_btc",
        "logs": "data/tipsy_logs",
        "root": "build",
    },
}


def _lane_root(lane: str, code: str) -> Path:
    """Return the directory a lane's files live under."""

    return (INSTANCES if LANES[lane]["root"] == "instance" else BUILDS) / f"tsa-{code}"


def _lane_path(lane: str, code: str, key: str) -> Path:
    """Return one lane file path."""

    return _lane_root(lane, code) / LANES[lane][key].format(code=code)


def _load_stands(code: str) -> pd.DataFrame:
    """Return the instance's stands with unit, area, species, site index, and coordinates."""

    from shapely import wkb

    root = INSTANCES / f"tsa-{code}"
    universe = pd.read_feather(next((root / "provenance" / "model_universe").glob("*.feather")))
    stands = universe[["au_id", "AREA_HA", "SPECIES_CD_1", "FEATURE_ID"]].copy()
    stands["SITE_INDEX"] = (
        pd.to_numeric(universe["SITE_INDEX"], errors="coerce")
        if "SITE_INDEX" in universe.columns
        else np.nan
    )
    if {"x", "y"} <= set(universe.columns):
        stands["x"] = universe["x"].to_numpy()
        stands["y"] = universe["y"].to_numpy()
        return stands
    combined = pd.read_feather(BUILDS / f"tsa-{code}" / "data" / "vri_combined_universe.feather")
    geometry = combined[["FEATURE_ID", "geometry"]].drop_duplicates("FEATURE_ID")
    merged = stands.merge(geometry, on="FEATURE_ID", how="left")
    centroids = merged["geometry"].map(
        lambda value: wkb.loads(value).centroid if isinstance(value, (bytes, bytearray)) else None
    )
    stands["x"] = [point.x if point is not None else np.nan for point in centroids]
    stands["y"] = [point.y if point is not None else np.nan for point in centroids]
    return stands


class PortalAnalysisUnitContext(AnalysisUnitContext):
    """Analysis-unit data from the instance universe, the raster, and the parameters.

    Parameters
    ----------
    stands : pandas.DataFrame
        Stands with ``au_id``, ``AREA_HA``, ``SPECIES_CD_1``, ``SITE_INDEX``, ``x``, ``y``.
    au_of_feature : dict of int to int
        Input feature identifier to analysis unit.
    zone_of_feature : dict of int to str
        Input feature identifier to BEC zone.
    site_index : dict of tuple to tuple
        ``(au_id, species)`` to ``(area-weighted site index, priced stands)``.
    inventory_index : dict of int to tuple
        Analysis unit to ``(inventory site index, stands)``.
    parameter_index : dict of int to float
        Input feature identifier to the parameter table's site index.
    """

    def __init__(
        self,
        *,
        stands: pd.DataFrame,
        au_of_feature: dict[int, int],
        zone_of_feature: dict[int, str],
        site_index: dict[tuple[int, str], tuple[float, int]],
        inventory_index: dict[int, tuple[float, int]],
        parameter_index: dict[int, float],
    ) -> None:
        self._stands = stands
        self._au_of_feature = au_of_feature
        self._zone_of_feature = zone_of_feature
        self._site_index = site_index
        self._inventory_index = inventory_index
        self._parameter_index = parameter_index

    def zone(self, feature_id: int) -> str:
        """Return the BEC zone of the unit's input row."""

        return self._zone_of_feature.get(feature_id, "")

    def stand_species(self, feature_id: int) -> tuple[str, ...]:
        """Return the unit's stand species codes, most frequent first."""

        au_id = self._au_of_feature.get(feature_id)
        if au_id is None:
            return ()
        counts = self._stands[self._stands["au_id"] == au_id]["SPECIES_CD_1"].dropna()
        return tuple(str(code) for code in counts.astype(str).value_counts().index)

    def priced_species(self, feature_id: int) -> frozenset[str]:
        """Return the species prefixes the unit has a site index for."""

        au_id = self._au_of_feature.get(feature_id)
        if au_id is None:
            return frozenset()
        return frozenset(species for (unit, species) in self._site_index if unit == au_id)

    def site_index_candidates(self, feature_id: int, species: str) -> tuple[SiteIndexCandidate, ...]:
        """Return the unit's site-index sources for one species, in priority order."""

        au_id = self._au_of_feature.get(feature_id)
        candidates: list[SiteIndexCandidate] = []
        if au_id is not None:
            raster = self._site_index.get((au_id, species[:2].upper()))
            if raster is not None:
                candidates.append(
                    SiteIndexCandidate(
                        source="site productivity raster", value=raster[0], stands=raster[1]
                    )
                )
            inventory = self._inventory_index.get(au_id)
            if inventory is not None:
                candidates.append(
                    SiteIndexCandidate(
                        source="inventory site index", value=inventory[0], stands=inventory[1]
                    )
                )
        parameter = self._parameter_index.get(feature_id)
        if parameter is not None:
            candidates.append(
                SiteIndexCandidate(source="TIPSY parameter table", value=parameter, stands=0)
            )
        return tuple(candidates)


def _site_index_table(
    stands: pd.DataFrame, siteprod: Path, bandmap: dict
) -> dict[tuple[int, str], tuple[float, int]]:
    """Return ``(au_id, species)`` to an area-weighted site index and its stand count."""

    import rasterio

    located = stands[stands["x"].notna() & stands["y"].notna()]
    coords = list(zip(located["x"], located["y"]))
    table: dict[tuple[int, str], tuple[float, int]] = {}
    with rasterio.open(siteprod) as source:
        nodata = source.nodata
        for species, band in bandmap["bands_1_based"].items():
            values = np.array([row[0] for row in source.sample(coords, indexes=band)], dtype=float)
            valid = np.isfinite(values) & (values > 0)
            if nodata is not None:
                valid &= values != nodata
            frame = pd.DataFrame(
                {
                    "au_id": located["au_id"].to_numpy(),
                    "area": located["AREA_HA"].to_numpy(dtype=float),
                    "value": np.where(valid, values, np.nan),
                }
            )
            frame = frame[frame["value"].notna() & (frame["area"] > 0)]
            for au_id, group in frame.groupby("au_id"):
                table[(int(au_id), species)] = (
                    round(float(np.average(group["value"], weights=group["area"])), 1),
                    int(len(group)),
                )
    return table


def _inventory_table(stands: pd.DataFrame) -> dict[int, tuple[float, int]]:
    """Return each unit's area-weighted inventory site index."""

    table: dict[int, tuple[float, int]] = {}
    usable = stands[stands["SITE_INDEX"].notna() & (stands["AREA_HA"] > 0)]
    for au_id, group in usable.groupby("au_id"):
        table[int(au_id)] = (
            round(
                float(
                    np.average(
                        group["SITE_INDEX"].to_numpy(dtype=float),
                        weights=group["AREA_HA"].to_numpy(dtype=float),
                    )
                ),
                1,
            ),
            int(len(group)),
        )
    return table


def _context(lane: str, code: str, fieldnames: Sequence[str], rows: Sequence[dict[str, str]]) -> PortalAnalysisUnitContext:
    """Build the analysis-unit context for one instance."""

    build = BUILDS / f"tsa-{code}"
    au_table = pd.read_csv(_lane_path(lane, code, "bundle_in") / "au_table.csv")
    stands = _load_stands(code)
    bandmap = json.loads(
        (build / "data" / "external" / "bc" / "siteprod" / "siteprod.bandmap.json").read_text()
    )
    siteprod = build / "data" / "external" / "bc" / "siteprod" / "siteprod.tif"
    params_path = build / "data" / f"tipsy_params_tsa{code}.xlsx"
    parameter_index: dict[int, float] = {}
    if params_path.is_file():
        params = pd.read_excel(params_path, sheet_name=0)
        if {"AU", "SI"} <= set(params.columns):
            parameter_index = {
                int(row.AU): float(row.SI)
                for row in params.itertuples(index=False)
                if pd.notna(row.AU) and pd.notna(row.SI)
            }
    au_of_feature = {
        int(row.source_managed_local_au_id): int(row.au_id)
        for row in au_table.itertuples(index=False)
        if pd.notna(row.source_managed_local_au_id)
    }
    zone_of_feature = {
        int(float(str(row["feature_id"]))): str(row.get("bec_zone") or "") for row in rows
    }
    return PortalAnalysisUnitContext(
        stands=stands,
        au_of_feature=au_of_feature,
        zone_of_feature=zone_of_feature,
        site_index=_site_index_table(stands, siteprod, bandmap),
        inventory_index=_inventory_table(stands),
        parameter_index=parameter_index,
    )


def fix_input(code: str, lane: str) -> dict[str, object]:
    """Rewrite one instance's raw input through the lane API and report the changes."""

    raw_path = _lane_path(lane, code, "input")
    fieldnames, rows = read_btc_input(raw_path)
    table = read_vri_species(INSTALL / "vriSpecies.txt")
    context = _context(lane, code, fieldnames, rows)
    prepared, report = prepare_btc_input(
        rows, fieldnames=fieldnames, species_table=table, context=context
    )
    write_btc_input(_lane_path(lane, code, "fixed"), fieldnames, prepared)
    payload = {"tsa": code, "lane": lane, "raw_input": str(raw_path), **report.as_dict()}
    _lane_path(lane, code, "report").write_text(
        json.dumps(payload, indent=2) + "\n", encoding="utf-8"
    )
    return payload


def run_btc(
    code: str, lane: str, timeout: float, wineprefix: str | None, display: str | None
) -> dict[str, object]:
    """Run BatchTIPSY on the prepared input and refuse an incomplete result."""

    import os

    from femic.pipeline.tipsy import run_btc_cli

    fixed = _lane_path(lane, code, "fixed")
    prepared = fixed.with_name(fixed.stem + "_prepared.csv")
    frame = pd.read_csv(fixed)
    for column in frame.columns:
        if column.startswith("genetic_worth"):
            frame[column] = pd.to_numeric(frame[column], errors="coerce").fillna(0.0)
        if "density" in column:
            frame[column] = pd.to_numeric(frame[column], errors="coerce").fillna(0).astype("int64")
    frame.to_csv(prepared, index=False)

    output = _lane_path(lane, code, "output")
    error = _lane_path(lane, code, "error")
    for path in (output, error):
        if path.exists():
            path.unlink()
    env = {
        key: value
        for key, value in (
            ("FEMIC_BTC_WINEPREFIX", wineprefix or os.environ.get("FEMIC_BTC_WINEPREFIX", "")),
            ("FEMIC_BTC_DISPLAY", display or os.environ.get("FEMIC_BTC_DISPLAY", "")),
        )
        if value
    }
    result = run_btc_cli(
        input_csv=prepared,
        mode="TSR",
        output_csv=output,
        error_csv=error,
        executable_path=INSTALL / "tipsybtc-wine.sh",
        report_template=INSTALL / "TimberSupply.rpt",
        copy_install=True,
        log_dir=_lane_path(lane, code, "logs"),
        run_id=f"{lane}_btc_{code}",
        timeout_seconds=timeout,
        env=env or None,
    )
    if result.exit_code != 0 or not output.is_file():
        raise RuntimeError(f"BatchTIPSY failed for TSA {code}: exit {result.exit_code}")
    rows = read_btc_output(output)
    error_rows = read_btc_output(error) if error.is_file() else []
    validate_btc_output(rows, error_rows=error_rows, ages=AGES)
    return {"output": str(output), "features": len(rows)}


def integrate(code: str, lane: str) -> dict[str, object]:
    """Replace the lane bundle's treated curves with the validated run."""

    bundle_in = _lane_path(lane, code, "bundle_in")
    bundle_out = _lane_path(lane, code, "bundle_out")
    bindings = read_au_table(bundle_in / "au_table.csv")
    rows = read_btc_output(_lane_path(lane, code, "output"))
    curve_of_feature = {binding.feature_id: binding.treated_curve_id for binding in bindings}
    points = treated_curve_points(rows, curve_of_feature=curve_of_feature, ages=AGES)
    merged = replace_treated_curves(
        existing=read_curve_points(bundle_in / "curve_points_table.csv"),
        replacement=points,
        bindings=bindings,
    )
    bundle_out.mkdir(parents=True, exist_ok=True)
    for name in ("au_table.csv", "curve_table.csv"):
        source = bundle_in / name
        if source.is_file():
            (bundle_out / name).write_bytes(source.read_bytes())
    write_curve_points(bundle_out / "curve_points_table.csv", merged)
    return {"bundle": str(bundle_out), "points": len(merged)}


def main() -> int:
    """Rebuild the lane for the requested instances.

    Returns
    -------
    int
        Zero when every instance completed.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--codes", nargs="+", required=True)
    parser.add_argument("--lane", choices=sorted(LANES), default="tsr")
    parser.add_argument("--timeout", type=float, default=900.0)
    parser.add_argument("--wineprefix", default=None, help="Wine prefix for BatchTIPSY")
    parser.add_argument("--display", default=None, help="X display for BatchTIPSY")
    parser.add_argument("--skip-btc", action="store_true", help="only rewrite the input")
    args = parser.parse_args()

    for raw_code in args.codes:
        code = raw_code.zfill(2)
        report = fix_input(code, args.lane)
        remapped = report["remapped"]
        fills = report["site_index_fills"]
        print(
            json.dumps(
                {
                    "tsa": code,
                    "lane": args.lane,
                    "rows_remapped": len({item["feature_id"] for item in fills}),
                    "codes": sorted(
                        {f"{item['raw_code']}->{item['mapped_code']}" for item in remapped}
                    ),
                    "site_index_fills": len(fills),
                },
                indent=2,
            )
        )
        if args.skip_btc:
            continue
        print(
            json.dumps(
                {
                    "tsa": code,
                    "btc": run_btc(code, args.lane, args.timeout, args.wineprefix, args.display),
                },
                indent=2,
            )
        )
        print(json.dumps({"tsa": code, "integrate": integrate(code, args.lane)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
