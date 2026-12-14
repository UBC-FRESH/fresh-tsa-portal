#!/usr/bin/env python3
"""Build one BC TSA screening instance: WS4 dataset + FHOPS pilot.

The screening instance is deliberately explicit about its limits:

- real TSA boundary from FADM_TSA;
- a grid clipped to the boundary, sized to roughly ``--target-cells`` cells;
- a deterministic age mosaic and a generic public yield curve;
- a volume-paced baseline schedule (not an optimized AAC plan);
- a first-period FHOPS integration pilot.

The output contract is stable so a full FEMIC/VRI/VDYP/TIPSY instance can
replace a screening instance later without changing the portal.
"""

from __future__ import annotations

import argparse
import csv
import itertools
import json
import math
import shutil
import subprocess
from datetime import UTC, datetime
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import yaml
from shapely.geometry import box

REPO_ROOT = Path(__file__).resolve().parents[1]
CATALOG_PATH = REPO_ROOT / "data" / "catalog" / "tsa_catalog.json"
BOUNDARY_PATH = REPO_ROOT / "data" / "catalog" / "tsa_boundaries.gpkg"
INSTANCES_ROOT = REPO_ROOT / "instances"

NATURAL_CURVE = ((0, 0), (40, 140), (80, 260), (120, 340), (200, 400))
MANAGED_CURVE = ((0, 0), (20, 80), (60, 260), (100, 340), (200, 400))
AGES = (40, 60, 80, 100, 120, 140)
MACHINES = (
    ("H1", "feller_buncher", 875.0),
    ("H2", "grapple_skidder", 925.0),
    ("H3", "roadside_processor", 1050.0),
    ("H4", "loader", 900.0),
)
FHOPS_TARGET_M3 = 120_000.0
FHOPS_DAILY_RATE = 1_000.0
FHOPS_BLOCKS = 8

RECIPE_TEMPLATE = """<?xml version="1.0" encoding="UTF-8"?>
<!-- BC TSA screening recipe: generic natural and managed curves, one CC
     treatment. This is a portal integration fixture, not a local yield model. -->
<ForestModel horizon="120" year="0" match="single">
  <curve id="natural_volume">
{natural_points}
  </curve>
  <curve id="managed_volume">
{managed_points}
  </curve>
  <define field="AU" column="AU"/>
  <define field="IFM" column="IFM"/>
  <define field="treatment"/>
  <input block="BLOCK" area="AREA_HA" age="F_AGE"/>
  <output messages="messages.csv" blocks="blocks.csv" features="features.csv"
          products="products.csv" treatments="treatments.csv"
          curves="curves.csv" tracknames="tracknames.csv"/>
  <select statement="IFM eq 'unmanaged'">
    <features>
      <attribute label="feature.Volume">
        <curve idref="natural_volume"/>
      </attribute>
    </features>
    <track>
      <treatment label="CC" minage="40" maxage="200">
        <produce>
          <assign field="treatment" value="'CC'"/>
        </produce>
        <transition>
          <assign field="IFM" value="'managed'"/>
        </transition>
      </treatment>
    </track>
  </select>
  <select statement="IFM eq 'managed'">
    <features>
      <attribute label="feature.Volume">
        <curve idref="managed_volume"/>
      </attribute>
    </features>
    <track/>
  </select>
  <select statement="IFM eq 'unmanaged' and treatment eq 'CC'">
    <products>
      <attribute label="product.Volume">
        <curve idref="natural_volume"/>
      </attribute>
    </products>
  </select>
</ForestModel>
"""


def _curve_value(points: tuple[tuple[float, float], ...], age: float) -> float:
    for (x0, y0), (x1, y1) in itertools.pairwise(points):
        if x0 <= age <= x1:
            return y0 + (y1 - y0) * (age - x0) / (x1 - x0)
    return points[-1][1]


def _write_csv(path: Path, rows: list[dict[str, object]], fields: list[str]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def _run(cmd: list[str], *, cwd: Path, log_path: Path) -> str:
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with log_path.open("a", encoding="utf-8") as log:
        log.write(f"\n$ {' '.join(cmd)}\n")
        log.flush()
        result = subprocess.run(
            cmd,
            cwd=cwd,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            check=False,
        )
        log.write(result.stdout)
        if result.returncode != 0:
            raise RuntimeError(
                f"command failed ({result.returncode}): {' '.join(cmd)}\n"
                f"{result.stdout[-4000:]}"
            )
        return result.stdout


def _catalog_row(slug: str) -> dict[str, object]:
    payload = json.loads(CATALOG_PATH.read_text(encoding="utf-8"))
    for row in payload["tsas"]:
        if row["slug"] == slug:
            return row
    raise SystemExit(f"slug not in catalog: {slug}")


def _boundary(code: str) -> gpd.GeoDataFrame:
    if not BOUNDARY_PATH.is_file():
        raise SystemExit(
            f"{BOUNDARY_PATH} is missing; it is built from the public FADM_TSA layer "
            "by `python scripts/build_catalog.py`"
        )
    frame = gpd.read_file(BOUNDARY_PATH, layer="tsa")
    frame = frame[frame["tsa_code"].astype(str).str.zfill(2) == code].copy()
    if frame.empty:
        raise SystemExit(f"no boundary for TSA {code}")
    return frame.to_crs("EPSG:3005")


def _make_grid(boundary: gpd.GeoDataFrame, target_cells: int) -> gpd.GeoDataFrame:
    geom = boundary.geometry.union_all()
    area_m2 = float(geom.area)
    cell_size = math.sqrt(area_m2 / max(target_cells, 1))
    for _attempt in range(4):
        minx, miny, maxx, maxy = geom.bounds
        xs = np.arange(minx, maxx + cell_size, cell_size)
        ys = np.arange(miny, maxy + cell_size, cell_size)
        cells = [box(x, y, x + cell_size, y + cell_size) for x in xs for y in ys]
        grid = gpd.GeoDataFrame({"geometry": cells}, crs="EPSG:3005")
        clipped = gpd.overlay(grid, boundary[["geometry"]], how="intersection", keep_geom_type=True)
        clipped = clipped.explode(index_parts=False).reset_index(drop=True)
        clipped["area_ha"] = clipped.geometry.area / 10_000.0
        clipped = clipped[clipped["area_ha"] >= 0.15 * (cell_size**2) / 10_000.0].copy()
        if len(clipped) >= max(40, target_cells // 3):
            break
        cell_size *= 0.7
    if clipped.empty:
        raise SystemExit("grid clip returned no cells")
    return clipped


def _age_for_point(x: float, y: float) -> int:
    index = (int(x / 1000.0) * 7 + int(y / 1000.0) * 13) % len(AGES)
    return AGES[index]


def _make_fragments(grid: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    fragments = grid.copy()
    centroids = fragments.geometry.centroid
    fragments["BLOCK"] = np.arange(1, len(fragments) + 1, dtype=int)
    fragments["AREA_HA"] = fragments["area_ha"].round(6)
    fragments["F_AGE"] = [
        _age_for_point(point.x, point.y) for point in centroids
    ]
    fragments["AU"] = 1
    fragments["IFM"] = "unmanaged"
    fragments["volume_per_ha"] = [
        _curve_value(NATURAL_CURVE, age) for age in fragments["F_AGE"]
    ]
    fragments["volume_m3"] = (
        fragments["AREA_HA"] * fragments["volume_per_ha"]
    ).round(3)
    return fragments


def _write_recipe(path: Path) -> None:
    def points(curve: tuple[tuple[float, float], ...]) -> str:
        return "\n".join(f'    <point x="{x}" y="{y}"/>' for x, y in curve)

    path.write_text(
        RECIPE_TEMPLATE.format(
            natural_points=points(NATURAL_CURVE),
            managed_points=points(MANAGED_CURVE),
        ),
        encoding="utf-8",
    )


def _write_schedule(instance: Path, fragments: pd.DataFrame, aac: float) -> pd.DataFrame:
    ordered = fragments.sort_values(["F_AGE", "BLOCK"], ascending=[False, True]).copy()
    ordered["volume_m3"] = ordered["volume_m3"].astype(float)
    cumulative = ordered["volume_m3"].cumsum()
    ordered["offset"] = (cumulative / max(aac, 1.0)).astype(int)
    schedule = ordered[ordered["offset"] <= 100][["BLOCK", "offset"]].copy()
    schedule["block_id"] = schedule["BLOCK"].astype(int)
    schedule["treatment"] = "CC"
    schedule = schedule[["block_id", "treatment", "offset"]]
    path = instance / "ws4" / "schedules" / "screening.csv"
    path.parent.mkdir(parents=True, exist_ok=True)
    schedule.to_csv(path, index=False)
    return schedule


def _summarize_ws4(run_dir: Path) -> dict[str, object]:
    account_path = run_dir / "account_values.csv"
    summary: dict[str, object] = {"run_dir": str(run_dir)}
    if not account_path.exists():
        return summary
    frame = pd.read_csv(account_path)
    if {"offset", "account", "value"} - set(frame.columns):
        return summary
    frame["value"] = pd.to_numeric(frame["value"], errors="coerce").fillna(0.0)
    harvested = frame[frame["account"].str.contains("HarvestedVolume", regex=False)]
    if harvested.empty:
        harvested = frame[frame["account"] == "product.Volume"]
    if not harvested.empty:
        by_offset = (
            harvested.groupby("offset", as_index=False)["value"].sum().sort_values("offset")
        )
        summary["harvested_total_m3"] = round(float(by_offset["value"].sum()), 3)
        summary["harvested_by_offset"] = [
            {"offset": int(row.offset), "volume_m3": round(float(row.value), 3)}
            for row in by_offset.itertuples()
        ]
    summary["accounts"] = sorted(frame["account"].unique().tolist())
    return summary


def _write_fhops(instance: Path, schedule: pd.DataFrame, fragments: pd.DataFrame) -> dict[str, object]:
    fhops_root = instance / "fhops"
    data_root = fhops_root / "data"
    data_root.mkdir(parents=True, exist_ok=True)

    first = schedule[schedule["offset"] < 10].head(FHOPS_BLOCKS)
    if len(first) < 2:
        first = schedule.head(FHOPS_BLOCKS)
    selected = fragments[fragments["BLOCK"].isin(first["block_id"])].copy()
    if selected.empty:
        raise RuntimeError("no blocks selected for FHOPS")
    total_area = float(selected["AREA_HA"].sum())
    block_rows: list[dict[str, object]] = []
    for row in selected.itertuples():
        volume = FHOPS_TARGET_M3 * float(row.AREA_HA) / total_area
        block_rows.append(
            {
                "id": f"TSA-{int(row.BLOCK)}",
                "landing_id": "L1",
                "harvest_system_id": "ground_fb_skid",
                "work_required": round(volume, 3),
                "earliest_start": 1,
                "latest_finish": 0,
            }
        )
    num_days = max(30, math.ceil(FHOPS_TARGET_M3 / FHOPS_DAILY_RATE) + 10)
    for row in block_rows:
        row["latest_finish"] = num_days

    machine_rows = [
        {
            "id": machine_id,
            "crew": f"C{machine_id}",
            "daily_hours": 10.0,
            "operating_cost": cost,
            "role": role,
        }
        for machine_id, role, cost in MACHINES
    ]
    landing_rows = [{"id": "L1", "daily_capacity": 2}]
    calendar_rows = [
        {"machine_id": machine_id, "day": day, "available": 1}
        for machine_id, _role, _cost in MACHINES
        for day in range(1, num_days + 1)
    ]
    rate_rows = [
        {
            "machine_id": machine_id,
            "block_id": row["id"],
            "rate": FHOPS_DAILY_RATE,
        }
        for machine_id, _role, _cost in MACHINES
        for row in block_rows
    ]

    _write_csv(
        data_root / "blocks.csv",
        block_rows,
        ["id", "landing_id", "harvest_system_id", "work_required", "earliest_start", "latest_finish"],
    )
    _write_csv(
        data_root / "machines.csv",
        machine_rows,
        ["id", "crew", "daily_hours", "operating_cost", "role"],
    )
    _write_csv(data_root / "landings.csv", landing_rows, ["id", "daily_capacity"])
    _write_csv(data_root / "calendar.csv", calendar_rows, ["machine_id", "day", "available"])
    _write_csv(
        data_root / "prod_rates.csv",
        rate_rows,
        ["machine_id", "block_id", "rate"],
    )
    scenario = {
        "name": f"{instance.name} first-period screening pilot",
        "num_days": num_days,
        "start_date": "2026-01-01",
        "data": {
            "blocks": "data/blocks.csv",
            "machines": "data/machines.csv",
            "landings": "data/landings.csv",
            "calendar": "data/calendar.csv",
            "prod_rates": "data/prod_rates.csv",
        },
        "objective_weights": {"production": 1.0, "mobilisation": 0.0},
    }
    (fhops_root / "scenario.yaml").write_text(
        yaml.safe_dump(scenario, sort_keys=False), encoding="utf-8"
    )

    log_path = instance / "build.log"
    _run(["fhops", "validate", "scenario.yaml"], cwd=fhops_root, log_path=log_path)
    _run(
        [
            "fhops",
            "solve-heur",
            "scenario.yaml",
            "--iters",
            "800",
            "--seed",
            "42",
            "--out",
            "heur_solution.csv",
        ],
        cwd=fhops_root,
        log_path=log_path,
    )
    solution_path = fhops_root / "heur_solution.csv"
    solution = pd.read_csv(solution_path) if solution_path.exists() else pd.DataFrame()
    makespan = int(solution["day"].max()) if "day" in solution.columns and not solution.empty else 0
    summary = {
        "scenario": "fhops/scenario.yaml",
        "solution": "fhops/heur_solution.csv",
        "blocks": len(block_rows),
        "target_volume_m3": round(float(sum(row["work_required"] for row in block_rows)), 3),
        "num_days": num_days,
        "daily_rate_m3": FHOPS_DAILY_RATE,
        "solution_rows": len(solution),
        "blocks_assigned": int(solution["block_id"].nunique()) if "block_id" in solution.columns else 0,
        "makespan_day": makespan,
        "note": "First-period integration pilot with a 120,000 m3 planning slice; not a production operating plan.",
    }
    (fhops_root / "summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    return summary


def build(slug: str, *, target_cells: int = 240, force: bool = False) -> dict[str, object]:
    row = _catalog_row(slug)
    instance = INSTANCES_ROOT / slug
    if instance.exists() and not force:
        existing = instance / "instance.json"
        if existing.exists():
            print(f"skip {slug}: instance exists (use --force)")
            return json.loads(existing.read_text(encoding="utf-8"))
        shutil.rmtree(instance)
    if instance.exists():
        shutil.rmtree(instance)
    instance.mkdir(parents=True, exist_ok=True)

    code = str(row["tsa_code"]).zfill(2)
    name = str(row["tsa_name"])
    aac = float(row["aac_m3"])
    boundary = _boundary(code)
    grid = _make_grid(boundary, target_cells)
    fragments = _make_fragments(grid)

    ws4_root = instance / "ws4"
    ws4_root.mkdir(parents=True, exist_ok=True)
    fragments[["BLOCK", "AREA_HA", "F_AGE", "AU", "IFM"]].to_csv(
        ws4_root / "fragments.csv", index=False
    )
    web = fragments.to_crs("EPSG:4326").copy()
    web["block_id"] = web["BLOCK"].astype(int)
    web["area_ha"] = web["AREA_HA"].astype(float)
    web["age"] = web["F_AGE"].astype(int)
    web["volume_m3"] = web["volume_m3"].astype(float)
    web[["block_id", "area_ha", "age", "volume_m3", "geometry"]].to_file(
        ws4_root / "fragments.geojson", driver="GeoJSON"
    )
    _write_recipe(ws4_root / "recipe.xml")

    log_path = instance / "build.log"
    _run(
        [
            "ws4",
            "build",
            "--xml",
            "ws4/recipe.xml",
            "--fragments",
            "ws4/fragments.csv",
            "--out",
            "ws4/build/compiled",
        ],
        cwd=instance,
        log_path=log_path,
    )
    _run(
        ["ws4", "validate", "--dataset", "ws4/build/compiled"],
        cwd=instance,
        log_path=log_path,
    )

    schedule = _write_schedule(instance, fragments, aac)
    _run(
        [
            "ws4",
            "simulate",
            "--dataset",
            "ws4/build/compiled",
            "--schedule",
            "ws4/schedules/screening.csv",
            "--years",
            "100",
            "--out",
            "ws4/runs/screening",
        ],
        cwd=instance,
        log_path=log_path,
    )
    ws4_summary = _summarize_ws4(instance / "ws4" / "runs" / "screening")
    (ws4_root / "summary.json").write_text(
        json.dumps(ws4_summary, indent=2) + "\n", encoding="utf-8"
    )

    fhops_summary = _write_fhops(instance, schedule, fragments)
    scheduled = fragments[fragments["BLOCK"].isin(schedule["block_id"])]

    payload = {
        "schema_version": "fresh.tsa_portal.instance.v1",
        "slug": slug,
        "tsa_code": code,
        "tsa_name": name,
        "region": row["region"],
        "aac_m3": int(aac),
        "effective_date": row["effective_date"],
        "area_ha": float(row["area_ha"]),
        "model_status": "screening",
        "model_note": row["model_note"],
        "grid": {
            "target_cells": target_cells,
            "blocks": len(fragments),
            "cell_area_ha_mean": round(float(fragments["AREA_HA"].mean()), 3),
        },
        "ws4": {
            "dataset": "ws4/build/compiled",
            "recipe": "ws4/recipe.xml",
            "fragments": "ws4/fragments.csv",
            "fragments_geojson": "ws4/fragments.geojson",
            "schedule": "ws4/schedules/screening.csv",
            "run": "ws4/runs/screening",
            "summary": "ws4/summary.json",
            "standing_volume_m3": round(float(fragments["volume_m3"].sum()), 3),
            "scheduled_volume_m3": round(float(scheduled["volume_m3"].sum()), 3),
            "scheduled_blocks": len(schedule),
        },
        "fhops": fhops_summary,
        "built_utc": datetime.now(UTC).isoformat(timespec="seconds"),
        "limits": [
            "Generic screening yield curve; not a local VDYP/TIPSY estimate.",
            "Deterministic synthetic age mosaic; not VRI.",
            "Volume-paced baseline schedule; not an optimized AAC plan.",
            "FHOPS first-period integration pilot; not a production operating plan.",
        ],
    }
    (instance / "instance.json").write_text(
        json.dumps(payload, indent=2) + "\n", encoding="utf-8"
    )
    print(
        f"built {slug}: {len(fragments)} blocks, "
        f"{payload['ws4']['scheduled_volume_m3']:,.0f} m3 scheduled, "
        f"{fhops_summary['solution_rows']} FHOPS assignments"
    )
    return payload


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--slug", required=True, help="tsa-01 ... tsa-48")
    parser.add_argument("--target-cells", type=int, default=240)
    parser.add_argument("--force", action="store_true")
    args = parser.parse_args(argv)
    build(args.slug, target_cells=args.target_cells, force=args.force)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
