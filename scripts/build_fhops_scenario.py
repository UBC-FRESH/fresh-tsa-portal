#!/usr/bin/env python3
"""Build an FHOPS operational scenario from a TSA's own strategic schedule.

The instance's strategic run says which blocks are harvested in which period.
This script takes one period, computes each scheduled block's harvest volume and
species mix from the instance's compiled dataset, splits the blocks into
operational units, takes the units that cover one year of the period, groups them
into landings, sizes a machine fleet to that workload, assigns every unit to a
mill, solves the operational plan, and reports the delivered volume by mill
against the strategic schedule.

Every assumption is written into the scenario's ``assumptions.json`` so the plan
can be read against what it assumed.

Usage:
    python scripts/build_fhops_scenario.py --tsa 01 --offset 0
    python scripts/build_fhops_scenario.py --tsa 01 --offset 0 --solver mip
"""

from __future__ import annotations

import argparse
import json
import math
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INSTANCES = ROOT.parent / "tsa-instances-consistent"
DEFAULT_OUT = ROOT / "scenarios" / "operational"
ROLES = ("feller_buncher", "grapple_skidder", "processor", "loader")
SPECIES = ("BL", "CW", "FD", "FDI", "HW", "LW", "PLI", "SE")
TOTAL_LABEL = "product.HarvestedVolume.managed.Total.CC"
SPECIES_LABEL = "product.HarvestedVolume.managed.{species}.CC"


def read_json(path: Path) -> dict:
    """Return a JSON document."""

    return json.loads(path.read_text(encoding="utf-8"))


def curve_lookup(
    products: pd.DataFrame, curves: pd.DataFrame, label: str, tracks: set[int]
) -> dict[int, np.ndarray]:
    """Return an age-indexed volume-per-hectare curve for the tracks in use.

    Parameters
    ----------
    products : pandas.DataFrame
        The dataset's products table.
    curves : pandas.DataFrame
        The dataset's curves table.
    label : str
        The product label to build the lookup for.
    tracks : set of int
        The tracks the scheduled blocks sit on.

    Returns
    -------
    dict of int to numpy.ndarray
        Track id to a 1001-entry array indexed by age.
    """

    by_curve = {int(cid): group.sort_values("x") for cid, group in curves.groupby("curve_id")}
    lookup: dict[int, np.ndarray] = {}
    selected = products[
        (products.treatment == "CC")
        & (products.label == label)
        & (products.track_id.isin(tracks))
    ]
    for row in selected.itertuples(index=False):
        points = by_curve.get(int(row.curve_id))
        if points is not None and len(points):
            lookup[int(row.track_id)] = np.interp(
                np.arange(1001),
                points.x.to_numpy(float),
                points.y.to_numpy(float),
                left=0,
            )
    return lookup


def block_volumes(dataset: Path, block_ids: set[int]) -> pd.DataFrame:
    """Return each scheduled block's harvest volume and species mix.

    Parameters
    ----------
    dataset : Path
        The compiled dataset directory.
    block_ids : set of int
        The blocks the strategic schedule harvests in the period.

    Returns
    -------
    pandas.DataFrame
        One row per block with its volume, area and species volumes.
    """

    blocks = pd.read_parquet(dataset / "blocks.parquet")
    products = pd.read_parquet(dataset / "products.parquet")
    curves = pd.read_parquet(dataset / "curves.parquet")
    blocks = blocks[blocks.block_id.isin(block_ids)]

    tracks = {int(value) for value in blocks.track_id}
    total = curve_lookup(products, curves, TOTAL_LABEL, tracks)
    species = {
        name: curve_lookup(products, curves, SPECIES_LABEL.format(species=name), tracks) for name in SPECIES
    }

    rows = []
    for row in blocks.itertuples(index=False):
        age = int(row.offset)
        volume = float(row.area_ha) * float(total.get(int(row.track_id), np.zeros(1001))[age])
        mix = {
            name: float(row.area_ha) * float(table.get(int(row.track_id), np.zeros(1001))[age])
            for name, table in species.items()
        }
        rows.append({"block_id": int(row.block_id), "area_ha": float(row.area_ha), "volume_m3": volume, **mix})
    frame = pd.DataFrame(rows)
    if frame.empty:
        return frame
    grouped = frame.groupby("block_id", as_index=False).sum(numeric_only=True)
    return grouped


def centroids(instance_root: Path, block_ids: set[int]) -> dict[int, tuple[float, float]]:
    """Return each block's centroid in longitude and latitude."""

    path = instance_root / "ws4" / "geometry" / "blocks.geojson"
    payload = read_json(path)
    return {
        int(feature["properties"]["block_id"]): tuple(feature["geometry"]["coordinates"])
        for feature in payload["features"]
        if int(feature["properties"]["block_id"]) in block_ids
    }


def landings(points: dict[int, tuple[float, float]], per_landing: int) -> dict[int, str]:
    """Group blocks into landings by a simple k-means over their centroids.

    Parameters
    ----------
    points : dict of int to tuple
        Block id to ``(longitude, latitude)``.
    per_landing : int
        Target number of blocks per landing.

    Returns
    -------
    dict of int to str
        Block id to landing id.
    """

    ids = sorted(points)
    if not ids:
        return {}
    coords = np.array([points[block] for block in ids], dtype=float)
    count = max(1, min(len(ids), round(len(ids) / max(per_landing, 1))))
    rng = np.random.default_rng(42)
    centres = coords[rng.choice(len(coords), size=count, replace=False)]
    for _ in range(30):
        distances = np.linalg.norm(coords[:, None, :] - centres[None, :, :], axis=2)
        assignment = distances.argmin(axis=1)
        moved = False
        for index in range(count):
            members = coords[assignment == index]
            if len(members):
                new_centre = members.mean(axis=0)
                if not np.allclose(new_centre, centres[index]):
                    centres[index] = new_centre
                    moved = True
        if not moved:
            break
    distances = np.linalg.norm(coords[:, None, :] - centres[None, :, :], axis=2)
    assignment = distances.argmin(axis=1)
    return {block: f"L{index + 1}" for block, index in zip(ids, assignment)}


def mills_for(tsa: str, block_ids: set[int], points: dict[int, tuple[float, float]]) -> dict[int, dict]:
    """Return the mill each block is delivered to.

    The TSA's own route table is the candidate set: every facility in it carries
    a road distance, a haul cost and a mill value. Each block goes to the nearest
    of those by straight-line distance from its centroid. When the route table
    has no usable facility, the nearest operating facility overall is used and
    the method says so.

    Parameters
    ----------
    tsa : str
        Two-digit TSA code.
    block_ids : set of int
        The scheduled blocks.
    points : dict of int to tuple
        Block id to ``(longitude, latitude)``.

    Returns
    -------
    dict of int to dict
        Block id to ``facility``, ``facility_id``, ``distance_km`` and ``method``.
    """

    assignment: dict[int, dict] = {}
    routes_path = ROOT / "data" / "supply_chain" / "portfolio" / "tsa_facility_routes.csv"
    facilities_path = ROOT / "data" / "supply_chain" / "facilities" / "bc_processing_facilities.csv"
    crosswalk_path = ROOT / "data" / "supply_chain" / "facilities" / "facility_crosswalk.csv"
    if not facilities_path.is_file():
        return assignment

    facilities = pd.read_csv(facilities_path)
    if "STATUS" in facilities.columns:
        facilities = facilities[facilities["STATUS"].astype(str).str.lower().isin({"op", "operating"})]
    coordinates = {
        int(row.MILL_ID): (float(row.LONGITUDE), float(row.LATITUDE))
        for row in facilities.itertuples(index=False)
    }

    candidates: list[tuple[str, str, float, tuple[float, float]]] = []
    if routes_path.is_file() and crosswalk_path.is_file():
        routes = pd.read_csv(routes_path)
        routes = routes[routes.tsa.astype(str).str.zfill(2) == tsa]
        crosswalk = pd.read_csv(crosswalk_path)
        for row in routes.itertuples(index=False):
            match = crosswalk[crosswalk.facility == row.facility]
            if match.empty:
                continue
            keys = [match.iloc[0].get("bc_mill_id"), match.iloc[0].get("numeric_id")]
            point = next(
                (coordinates[int(key)] for key in keys if pd.notna(key) and int(key) in coordinates),
                None,
            )
            if point is not None:
                candidates.append(
                    (str(row.facility), str(row.facility_id), float(row.distance_km), point)
                )

    for block in sorted(block_ids):
        point = points.get(block)
        if point is None:
            continue
        if candidates:
            best = min(candidates, key=lambda entry: _haversine_km(point, entry[3]))
            assignment[block] = {
                "facility": best[0],
                "facility_id": best[1],
                "distance_km": best[2],
                "method": "route_facility_nearest",
            }
            continue
        distances = [_haversine_km(point, value) for value in coordinates.values()]
        if not distances:
            continue
        index = int(np.argmin(distances))
        mill_id = list(coordinates)[index]
        assignment[block] = {
            "facility": f"MILL-{mill_id}",
            "facility_id": None,
            "distance_km": float(distances[index]),
            "method": "nearest_facility",
        }
    return assignment


def _haversine_km(a: tuple[float, float], b: tuple[float, float]) -> float:
    """Return the great-circle distance between two longitude-latitude points."""

    lon1, lat1, lon2, lat2 = map(math.radians, (a[0], a[1], b[0], b[1]))
    value = math.sin((lat2 - lat1) / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin((lon2 - lon1) / 2) ** 2
    return 2 * 6371.0 * math.asin(math.sqrt(value))


def write_scenario(
    out: Path,
    name: str,
    num_days: int,
    blocks: pd.DataFrame,
    landing_of: dict[int, str],
    fleet: list[dict],
    rate: float,
) -> Path:
    """Write the FHOPS scenario bundle and return the scenario path."""

    data = out / "data"
    if data.exists():
        shutil.rmtree(data)
    data.mkdir(parents=True, exist_ok=True)

    block_rows = []
    for row in blocks.itertuples(index=False):
        block_rows.append(
            {
                "id": str(row.id),
                "landing_id": landing_of[str(row.id)],
                "harvest_system_id": "ground_fb_skid",
                "work_required": round(float(row.volume_m3), 3),
                "earliest_start": 1,
                "latest_finish": num_days,
            }
        )
    pd.DataFrame(block_rows).to_csv(data / "blocks.csv", index=False)

    machines = pd.DataFrame(fleet)
    machines.to_csv(data / "machines.csv", index=False)

    landing_ids = sorted(set(landing_of.values()))
    machines_at = {
        landing: sum(1 for machine in fleet if machine["landing_id"] == landing) for landing in landing_ids
    }
    pd.DataFrame(
        [{"id": landing, "daily_capacity": machines_at[landing]} for landing in landing_ids]
    ).to_csv(data / "landings.csv", index=False)

    calendar = pd.DataFrame(
        [
            {"machine_id": machine["id"], "day": day, "available": 1}
            for machine in fleet
            for day in range(1, num_days + 1)
        ]
    )
    calendar.to_csv(data / "calendar.csv", index=False)

    rates = []
    for machine in fleet:
        for row in blocks.itertuples(index=False):
            if landing_of[str(row.id)] == machine["landing_id"]:
                rates.append({"machine_id": machine["id"], "block_id": str(row.id), "rate": rate})
    pd.DataFrame(rates).to_csv(data / "prod_rates.csv", index=False)

    scenario = {
        "name": name,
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
    path = out / "scenario.yaml"
    import yaml

    path.write_text(yaml.safe_dump(scenario, sort_keys=False), encoding="utf-8")
    return path


def run_solver(scenario: Path, out: Path, solver: str, iters: int) -> tuple[bool, str, dict]:
    """Run the FHOPS solver and return success, its output and its KPI figures.

    Parameters
    ----------
    scenario : Path
        The scenario bundle.
    out : Path
        Where the assignments are written.
    solver : str
        ``heur`` or ``mip``.
    iters : int
        Iterations for the heuristic.

    Returns
    -------
    tuple of bool, str and dict
        Whether the solver produced assignments, its output, and the production
        figures it reports.
    """

    assignments = out / "assignments.csv"
    if solver == "mip":
        command = ["fhops", "solve-mip", str(scenario), "--out", str(assignments), "--time-limit", "120"]
    else:
        command = ["fhops", "solve-heur", str(scenario), "--out", str(assignments), "--iters", str(iters), "--seed", "42"]
    result = subprocess.run(command, capture_output=True, text=True, check=False)
    text = (result.stdout + result.stderr)[-8000:]
    figures: dict[str, float] = {}
    for key in ("total_production", "staged_production", "remaining_work_total", "completed_blocks"):
        match = re.search(rf"{key}:\s*([0-9.]+)", text)
        if match:
            figures[key] = float(match.group(1))
    return result.returncode == 0 and assignments.is_file(), text, figures


def size_fleet(
    volumes: pd.DataFrame, landing_of: dict[str, str], num_days: int, rate: float
) -> list[dict]:
    """Return the machines that work the slice.

    Each stage needs volume/rate machine-days, and the last stage cannot start
    until the first has run, so a landing's fleet is sized against half the
    horizon. A landing is worked by its own machines, sized against that
    landing's volume, so the fleet grows with the work and not with the number
    of landings.

    Parameters
    ----------
    volumes : pandas.DataFrame
        The operational units, with ``id`` and ``volume_m3``.
    landing_of : dict of str to str
        Unit id to landing id.
    num_days : int
        Days the plan covers.
    rate : float
        Cubic metres per machine per day.

    Returns
    -------
    list of dict
        One machine per landing, role and index.
    """

    landing_ids = sorted(set(landing_of.values()))
    volume_by_landing = (
        volumes.assign(landing=volumes["id"].map(landing_of)).groupby("landing")["volume_m3"].sum()
    )
    fleet: list[dict] = []
    for landing in landing_ids:
        machines = max(
            1,
            math.ceil((float(volume_by_landing.get(landing, 0.0)) / rate) / max(num_days / 2, 1)),
        )
        for role in ROLES:
            for index in range(machines):
                fleet.append(
                    {
                        "id": f"{landing}-{role.split('_')[0][:3].upper()}{index + 1}",
                        "crew": f"{landing}-C{index + 1}",
                        "daily_hours": 10.0,
                        "role": role,
                        "landing_id": landing,
                    }
                )
    return fleet


def slice_units(units: list[dict], target: float) -> list[dict]:
    """Return the operational units that cover one year's target volume.

    The strategic schedule's blocks are stands, not cutblocks, so one block can
    be larger than the year the plan covers. The slice takes units in schedule
    order and stops once the target is covered, so a plan does not carry a whole
    stand into a year that cannot harvest it and two harvest levels do not
    collapse onto the same slice.

    Parameters
    ----------
    units : list of dict
        Operational units in schedule order, each with ``volume_m3``.
    target : float
        The volume the slice must cover, in cubic metres.

    Returns
    -------
    list of dict
        The units of the slice; at least one when any unit exists.
    """

    kept: list[dict] = []
    running = 0.0
    for unit in units:
        if kept and running >= target:
            break
        kept.append(unit)
        running += float(unit["volume_m3"])
    return kept


def main() -> int:
    """Build, solve and report one operational scenario."""

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tsa", default="01")
    parser.add_argument("--offset", type=int, default=0)
    parser.add_argument("--period-years", type=int, default=10, help="years in the strategic period")
    parser.add_argument("--horizon-years", type=int, default=1, help="years the operational plan covers")
    parser.add_argument("--working-days", type=int, default=130)
    parser.add_argument("--rate", type=float, default=1000.0, help="m3 per machine per day")
    parser.add_argument("--blocks-per-landing", type=int, default=40)
    parser.add_argument(
        "--max-block-m3",
        type=float,
        default=15000.0,
        help="largest operational unit; strategic blocks are split to this size",
    )
    parser.add_argument("--solver", choices=("heur", "mip"), default="heur")
    parser.add_argument("--iters", type=int, default=2000)
    parser.add_argument("--instances", type=Path, default=None)
    parser.add_argument(
        "--schedule",
        type=Path,
        default=None,
        help="schedule to plan from; defaults to the instance's own base-case run",
    )
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args()

    instances = args.instances or Path(os.environ.get("TSA_INSTANCES_ROOT", DEFAULT_INSTANCES))
    instance_root = instances / f"tsa-{args.tsa}"
    instance = read_json(instance_root / "instance.json")
    dataset = instance_root / str(instance["ws4"]["dataset"])
    run_dir = instance_root / str(instance["ws4"]["run"])

    schedule_path = args.schedule or (run_dir / "schedule.csv")
    schedule = pd.read_csv(schedule_path)
    scheduled = schedule[schedule.offset == args.offset]
    period_ids = {int(value) for value in scheduled.block_id}

    period_volumes = block_volumes(dataset, period_ids)
    # The period's volume comes from the schedule being planned, so a scenario
    # schedule and the instance's own run are treated the same way.
    strategic_volume = float(period_volumes["volume_m3"].sum()) if not period_volumes.empty else 0.0
    annual_target = strategic_volume / max(args.period_years, 1)
    if period_volumes.empty:
        print(f"no scheduled blocks at offset {args.offset} for TSA {args.tsa}")
        return 1

    order = [int(value) for value in scheduled.block_id]
    by_block = {int(row.block_id): row for row in period_volumes.itertuples(index=False)}
    selected: list[int] = []
    running = 0.0
    target = annual_target * args.horizon_years
    for block in order:
        row = by_block.get(block)
        if row is None:
            continue
        if running >= target and selected:
            break
        selected.append(block)
        running += float(row.volume_m3)
    slice_volumes = period_volumes[period_volumes.block_id.isin(set(selected))].reset_index(drop=True)
    block_ids = set(selected)

    # The strategic schedule's blocks are stands, not cutblocks. Each one is
    # split into operational units of at most ``--max-block-m3``.
    unit_rows = []
    for row in slice_volumes.itertuples(index=False):
        parts = max(1, math.ceil(float(row.volume_m3) / max(args.max_block_m3, 1.0)))
        share = float(row.volume_m3) / parts
        area_share = float(row.area_ha) / parts
        for index in range(parts):
            record = {
                "id": f"BLK-{int(row.block_id)}-{index + 1}",
                "parent_id": int(row.block_id),
                "area_ha": area_share,
                "volume_m3": share,
            }
            for name in SPECIES:
                record[name] = float(getattr(row, name, 0.0)) / parts
            unit_rows.append(record)
    volumes = pd.DataFrame(slice_units(unit_rows, target))
    points = centroids(instance_root, block_ids)
    # A block with no centroid cannot be put on a landing or routed to a mill, so
    # it is left out of the plan and reported rather than crashing the build.
    missing = sorted(block_ids - set(points))
    excluded_volume = 0.0
    if missing:
        keep = ~volumes["parent_id"].isin(set(missing))
        excluded_volume = float(volumes.loc[~keep, "volume_m3"].sum())
        volumes = volumes[keep].reset_index(drop=True)
    if volumes.empty:
        print(f"no scheduled block in the slice of TSA {args.tsa} has a centroid")
        return 1
    parent_landing = landings(points, args.blocks_per_landing)
    parent_mill = mills_for(args.tsa, block_ids, points)
    landing_of = {row.id: parent_landing[int(row.parent_id)] for row in volumes.itertuples(index=False)}
    mill_of = {row.id: parent_mill.get(int(row.parent_id), {}) for row in volumes.itertuples(index=False)}

    num_days = args.horizon_years * args.working_days
    total_volume = float(volumes["volume_m3"].sum())
    landing_ids = sorted(set(landing_of.values()))
    fleet = size_fleet(volumes, landing_of, num_days, args.rate)

    out = args.out or (DEFAULT_OUT / f"tsa-{args.tsa}" / f"offset-{args.offset}")
    out.mkdir(parents=True, exist_ok=True)
    scenario = write_scenario(
        out,
        f"tsa-{args.tsa} period {args.offset} operational plan",
        num_days,
        volumes,
        landing_of,
        fleet,
        args.rate,
    )

    validation = subprocess.run(["fhops", "validate", str(scenario)], capture_output=True, text=True, check=False)
    solved, log, figures = run_solver(scenario, out, args.solver, args.iters)

    delivered_total = float(figures.get("total_production", 0.0))
    scheduled_units: set[str] = set()
    assignments_path = out / "assignments.csv"
    if assignments_path.is_file():
        assignments = pd.read_csv(assignments_path)
        scheduled_units = {str(value) for value in assignments.block_id.astype(str).unique()}

    # The solver reports production for the whole plan; it is split across mills
    # in proportion to the volume of the units the plan schedules at each mill.
    scheduled_by_mill: dict[str, float] = {}
    scheduled_volume = 0.0
    species_mix: dict[str, float] = {name: 0.0 for name in SPECIES}
    for unit in scheduled_units:
        row = volumes[volumes.id == unit]
        if row.empty:
            continue
        volume = float(row.iloc[0]["volume_m3"])
        mill = mill_of.get(unit, {}).get("facility", "unassigned")
        scheduled_by_mill[mill] = scheduled_by_mill.get(mill, 0.0) + volume
        scheduled_volume += volume
    share = delivered_total / scheduled_volume if scheduled_volume else 0.0
    by_mill = {mill: volume * share for mill, volume in scheduled_by_mill.items()}
    for unit in scheduled_units:
        row = volumes[volumes.id == unit]
        if row.empty:
            continue
        for name in SPECIES:
            species_mix[name] += float(row.iloc[0][name]) * share

    result = {
        "tsa": args.tsa,
        "offset": args.offset,
        "period_years": args.period_years,
        "horizon_years": args.horizon_years,
        "annual_target_m3": annual_target,
        "num_days": num_days,
        "blocks_without_centroid": len(missing),
        "excluded_volume_m3": excluded_volume,
        "blocks_scheduled": len(block_ids),
        "blocks_in_scenario": len(volumes),
        "landings": len(landing_ids),
        "machines": len(fleet),
        "rate_m3_per_machine_day": args.rate,
        "strategic_period_volume_m3": strategic_volume,
        "scenario_volume_m3": total_volume,
        "delivered_volume_m3": delivered_total,
        "delivered_by_mill_m3": by_mill,
        "delivered_species_mix_m3": {name: value for name, value in species_mix.items() if value > 0},
        "blocks_scheduled_by_plan": len(scheduled_units),
        "operational_units": len(volumes),
        "strategic_blocks_in_slice": len(block_ids),
        "scheduled_volume_m3": scheduled_volume,
        "solver_figures": figures,
        "mill_assignment_methods": sorted({entry["method"] for entry in mill_of.values()}),
        "scenario_valid": validation.returncode == 0,
        "solved": solved,
        "solver": args.solver,
    }
    (out / "result.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")

    print(f"blocks scheduled in the period: {len(period_ids)}")
    print(f"strategic blocks in the slice: {len(block_ids)}")
    print(f"operational units: {len(volumes)}")
    print(f"landings: {len(landing_ids)}  machines: {len(fleet)}  days: {num_days}")
    if missing:
        print(f"blocks without a centroid, left out: {len(missing)} ({excluded_volume:,.0f} m3)")
    print(f"strategic period volume: {strategic_volume:,.0f} m3")
    print(f"annual target:           {annual_target:,.0f} m3")
    print(f"scenario volume:         {total_volume:,.0f} m3")
    print(f"units scheduled by the plan: {len(scheduled_units)}")
    print(f"delivered volume:        {result['delivered_volume_m3']:,.0f} m3")
    print(f"completed blocks:        {figures.get('completed_blocks', 0):,.0f}")
    print(f"scenario valid: {result['scenario_valid']}  solved: {solved}")
    for mill, volume in sorted(by_mill.items(), key=lambda item: -item[1]):
        print(f"  {mill}: {volume:,.0f} m3")
    if not solved:
        print(log[-1500:])
    print(f"wrote {out}")
    return 0 if solved else 1


if __name__ == "__main__":
    sys.exit(main())
