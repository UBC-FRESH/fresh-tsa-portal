"""The operational scenario builder turns a strategic schedule into FHOPS inputs."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

import build_fhops_scenario as builder


def _dataset(root: Path) -> Path:
    """Write a two-track, two-block dataset and return its path."""

    dataset = root / "compiled"
    dataset.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(
        [
            {"block_id": 1, "track_id": 1, "offset": 50, "area_ha": 10.0},
            {"block_id": 2, "track_id": 2, "offset": 50, "area_ha": 20.0},
        ]
    ).to_parquet(dataset / "blocks.parquet", index=False)
    pd.DataFrame(
        [
            {"track_id": 1, "treatment": "CC", "label": builder.TOTAL_LABEL, "curve_id": 1},
            {"track_id": 2, "treatment": "CC", "label": builder.TOTAL_LABEL, "curve_id": 2},
            {"track_id": 1, "treatment": "CC", "label": builder.SPECIES_LABEL.format(species="PLI"), "curve_id": 3},
        ]
    ).to_parquet(dataset / "products.parquet", index=False)
    pd.DataFrame(
        [
            {"curve_id": 1, "x": 0.0, "y": 0.0},
            {"curve_id": 1, "x": 100.0, "y": 300.0},
            {"curve_id": 2, "x": 0.0, "y": 0.0},
            {"curve_id": 2, "x": 100.0, "y": 200.0},
            {"curve_id": 3, "x": 0.0, "y": 0.0},
            {"curve_id": 3, "x": 100.0, "y": 150.0},
        ]
    ).to_parquet(dataset / "curves.parquet", index=False)
    return dataset


def test_block_volumes_reads_the_curve_at_the_block_age(tmp_path: Path) -> None:
    """A block's volume is its area times the curve value at its age."""

    dataset = _dataset(tmp_path)
    frame = builder.block_volumes(dataset, {1, 2})
    volumes = dict(zip(frame.block_id, frame.volume_m3))
    assert volumes[1] == 10.0 * 150.0
    assert volumes[2] == 20.0 * 100.0


def test_block_volumes_reports_the_species_mix(tmp_path: Path) -> None:
    """The species volume follows the species curve."""

    dataset = _dataset(tmp_path)
    frame = builder.block_volumes(dataset, {1})
    assert float(frame.iloc[0]["PLI"]) == 10.0 * 75.0


def test_every_scheduled_block_gets_a_landing() -> None:
    """The landing assignment covers every block and is stable."""

    points = {index: (float(index), float(index % 5)) for index in range(1, 81)}
    assignment = builder.landings(points, 40)
    assert set(assignment) == set(points)
    assert len(set(assignment.values())) == 2


def test_the_haversine_distance_is_symmetric() -> None:
    """A known pair of points gives the same distance in both directions."""

    a, b = (-118.0, 49.0), (-117.0, 50.0)
    assert abs(builder._haversine_km(a, b) - builder._haversine_km(b, a)) < 1e-9
    assert builder._haversine_km(a, a) == 0.0


def test_a_block_without_a_route_takes_the_nearest_facility(tmp_path: Path, monkeypatch) -> None:
    """Without a tactical route the nearest facility by distance is used."""

    facilities = tmp_path / "data" / "supply_chain" / "facilities"
    facilities.mkdir(parents=True)
    pd.DataFrame(
        [
            {"MILL_ID": 1, "LATITUDE": 49.0, "LONGITUDE": -118.0, "STATUS": "Op"},
            {"MILL_ID": 2, "LATITUDE": 50.0, "LONGITUDE": -117.0, "STATUS": "Op"},
        ]
    ).to_csv(facilities / "bc_processing_facilities.csv", index=False)
    monkeypatch.setattr(builder, "ROOT", tmp_path)

    assignment = builder.mills_for("99", {1}, {1: (-117.9, 49.1)})
    assert assignment[1]["facility"] == "MILL-1"
    assert assignment[1]["method"] == "nearest_facility"


def test_the_scenario_bundle_is_written(tmp_path: Path) -> None:
    """The scenario and its five tables are written."""

    volumes = pd.DataFrame(
        [{"id": "BLK-1-1", "parent_id": 1, "area_ha": 10.0, "volume_m3": 1000.0, "PLI": 1000.0}]
    )
    landing_of = {"BLK-1-1": "L1"}
    fleet = [
        {
            "id": "L1-FEL1",
            "crew": "L1-C1",
            "daily_hours": 10.0,
            "operating_cost": 900.0,
            "role": "feller_buncher",
            "landing_id": "L1",
        }
    ]
    path = builder.write_scenario(tmp_path / "out", "test", 10, volumes, landing_of, fleet, 1000.0)
    assert path.is_file()
    payload = json.loads(json.dumps(__import__("yaml").safe_load(path.read_text())))
    assert payload["num_days"] == 10
    for table in ("blocks", "machines", "landings", "calendar", "prod_rates"):
        assert (path.parent / payload["data"][table]).is_file()
    blocks = pd.read_csv(path.parent / "data" / "blocks.csv")
    assert blocks.iloc[0]["work_required"] == 1000.0


def test_the_slice_stops_at_the_year_target() -> None:
    """A stand larger than the year's target is not carried whole into the plan."""

    units = [
        {"id": "BLK-1-1", "volume_m3": 400_000.0},
        {"id": "BLK-1-2", "volume_m3": 400_000.0},
        {"id": "BLK-2-1", "volume_m3": 400_000.0},
    ]
    kept = builder.slice_units(units, 250_000.0)
    assert [unit["id"] for unit in kept] == ["BLK-1-1"]
    assert sum(unit["volume_m3"] for unit in kept) == 400_000.0


def test_the_slice_covers_the_target_when_units_are_small() -> None:
    """Units are taken in schedule order until the target is covered."""

    units = [{"id": f"BLK-1-{index}", "volume_m3": 10_000.0} for index in range(1, 11)]
    kept = builder.slice_units(units, 45_000.0)
    assert len(kept) == 5
    assert sum(unit["volume_m3"] for unit in kept) == 50_000.0


def test_an_empty_slice_stays_empty() -> None:
    """No units give no slice."""

    assert builder.slice_units([], 100_000.0) == []


def test_a_landing_is_worked_by_machines_sized_to_its_own_volume() -> None:
    """The fleet grows with the work, not with the number of landings."""

    volumes = pd.DataFrame(
        [
            {"id": "BLK-1-1", "parent_id": 1, "volume_m3": 60_000.0},
            {"id": "BLK-2-1", "parent_id": 2, "volume_m3": 60_000.0},
        ]
    )
    landing_of = {"BLK-1-1": "L1", "BLK-2-1": "L2"}
    fleet = builder.size_fleet(volumes, landing_of, num_days=130, rate=1000.0)
    machines = [machine for machine in fleet if machine["role"] == "feller_buncher"]
    assert len(machines) == 2
    assert {machine["landing_id"] for machine in machines} == {"L1", "L2"}


def test_a_single_landing_keeps_the_whole_workload() -> None:
    """One landing carries every machine the workload needs."""

    volumes = pd.DataFrame(
        [{"id": f"BLK-1-{index}", "parent_id": 1, "volume_m3": 20_000.0} for index in range(1, 6)]
    )
    landing_of = {f"BLK-1-{index}": "L1" for index in range(1, 6)}
    fleet = builder.size_fleet(volumes, landing_of, num_days=130, rate=1000.0)
    machines = [machine for machine in fleet if machine["role"] == "feller_buncher"]
    # 100,000 m3 at 1,000 m3 a machine-day over half of 130 days needs two machines.
    assert len(machines) == 2
