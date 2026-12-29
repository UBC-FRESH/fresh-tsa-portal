from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import pytest
import yaml
from fresh_tipsy.btc import CurvePoint

import model_contracts
from scripts import rebuild_tsr_regeneration_bundle as rebuild  # type: ignore[attr-defined]
from scripts import sync_compiled_curves as curve_sync  # type: ignore[attr-defined]

PORTAL = Path(__file__).resolve().parents[1]
DATASET = PORTAL.parent / "tsa-instances-consistent"
DATA = PORTAL / "data" / "tsr_regeneration_assumptions"


def test_extracted_assumption_tables_have_the_published_rows() -> None:
    table21 = json.loads((DATA / "tsa-02_table21.json").read_text(encoding="utf-8"))
    assert len(table21["rows"]) == 49
    # The published table has a few 99/101/110 rounding/typo rows; the builder
    # normalizes the retained composition rather than treating them as exact.
    assert all(95 <= sum(row["composition"].values()) <= 115 for row in table21["rows"])
    appendix = json.loads((DATA / "tsa-17_appendix_a.json").read_text(encoding="utf-8"))
    assert len(appendix["rows"]) == 61
    assert {row["unit"] for row in appendix["rows"]} >= {"S_1_ESSF", "H_3_ICH", "D_3_SBS"}
    table19 = json.loads((DATA / "tsa-25_table19.json").read_text(encoding="utf-8"))
    assert len(table19["rows"]) == 32
    assert any(row["species"] == "CW" and row["site_index_class"] == "16to20" for row in table19["rows"])
    table17 = json.loads((DATA / "tsa-30_table17.json").read_text(encoding="utf-8"))
    assert len(table17["rows"]) == 10
    assert any(row["analysis_unit"] == "Alder" for row in table17["rows"])
    table29 = json.loads((DATA / "tsa-04_table29.json").read_text(encoding="utf-8"))
    covered = sorted(unit for row in table29["rows"] for unit in row["analysis_units"])
    assert covered == [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 21, 22, 23, 24, 25, 26, 27, 28, 29]


@pytest.mark.parametrize(
    ("builder", "features", "analysis_units"),
    [
        ("build_tsa_02", 48, 48),
        ("build_tsa_04", 45, 33),
        ("build_tsa_10", 12, 24),
        ("build_tsa_14", 87, 24),
        ("build_tsa_15", 27, 27),
        ("build_tsa_17", 24, 24),
        ("build_tsa_20", 48, 18),
        ("build_tsa_22", 69, 69),
        ("build_tsa_25", 9, 9),
        ("build_tsa_27", 21, 21),
        ("build_tsa_30", 48, 48),
        ("build_tsa_31", 33, 33),
        ("build_tsa_38", 21, 21),
        ("build_tsa_43", 18, 18),
    ],
)
@pytest.mark.skipif(not DATASET.is_dir(), reason="consistent instance bundle not available")
def test_regeneration_builders_are_complete(builder: str, features: int, analysis_units: int) -> None:
    rows, crosswalk = rebuild.BUILDERS[builder]()
    assert len(rows) == features
    assert len(crosswalk) == analysis_units
    assert len({int(row["feature_id"]) for row in rows}) == len(rows)
    for row in rows:
        species = [
            str(row[f"planted_species{i}"] or row[f"natural_species{i}"] or "")
            for i in range(1, 6)
        ]
        assert any(species)
        assert float(row["oaf1"]) > 0 and float(row["oaf2"]) > 0


def test_remaining_eight_assumption_files_are_complete() -> None:
    counts = {
        "tsa-10_table23.json": 25,
        "tsa-14_tables21_22.json": 10,
        "tsa-27_table32.json": 15,
        "tsa-31_table17.json": 8,
        "tsa-38_table27.json": 38,
        "tsa-43_table_a9.json": 20,
    }
    for name, expected in counts.items():
        payload = json.loads((DATA / name).read_text(encoding="utf-8"))
        assert len(payload["rows"]) == expected, name
    tsa20 = json.loads((DATA / "tsa-20_table16.json").read_text(encoding="utf-8"))
    for leading, rows in tsa20["rows_by_leading"].items():
        assert sum(float(row["weight_pct"]) for row in rows) == pytest.approx(100.0), leading
        for row in rows:
            assert sum(float(item["percent"]) for item in row["composition"]) == pytest.approx(100.0)
    tsa15 = json.loads((DATA / "tsa-15_documented_defaults.json").read_text(encoding="utf-8"))
    assert tsa15["defaults"]["oaf1"] == 0.85
    assert tsa15["genetic_worth_pct_by_species"]["Sw"] == 10.5


@pytest.mark.skipif(not DATASET.is_dir(), reason="consistent instance bundle not available")
def test_tsa_04_multi_method_regime_weights_sum_to_one() -> None:
    _rows, crosswalk = rebuild.build_tsa_04()
    multi = [item for item in crosswalk if len(item["features"]) > 1]
    assert multi
    for item in multi:
        assert sum(fraction for _fid, fraction in item["features"]) == pytest.approx(1.0)


@pytest.mark.skipif(not DATASET.is_dir(), reason="consistent instance bundle not available")
def test_published_minimum_harvest_ages_and_tsa38_methods() -> None:
    rows15, crosswalk15 = rebuild.build_tsa_15()
    assert {int(item["minimum_harvest_age"]) for item in crosswalk15} == {60, 80}
    assert all(row["planted_percent"] == 100 for row in rows15)

    _rows27, crosswalk27 = rebuild.build_tsa_27()
    ages = [int(item["minimum_harvest_age"]) for item in crosswalk27]
    assert min(ages) == 65 and max(ages) == 120

    rows38, crosswalk38 = rebuild.build_tsa_38()
    assert all(row["planted_percent"] == 100 for row in rows38)
    assert all(float(row["planted_density1"]) > 0 for row in rows38)
    assert all(item["composition"] for item in crosswalk38)
    assert any(item["rating"] in {"G", "M", "P"} for item in crosswalk38)


def test_rebuild_requires_a_contract_declaration(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    contract_path = tmp_path / "tsa-99.yaml"
    contract_path.write_text(
        yaml.safe_dump({"slug": "tsa-99", "status": "canonical", "canonical": {}}),
        encoding="utf-8",
    )
    monkeypatch.setattr(model_contracts, "load_contract", lambda slug: yaml.safe_load(contract_path.read_text()))
    with pytest.raises(SystemExit, match="no regeneration_rebuild declaration"):
        rebuild.rebuild("tsa-99", dry_run=True)


def test_all_rebuilt_contracts_declare_a_regeneration_builder() -> None:
    for slug in (
        "tsa-02", "tsa-04", "tsa-10", "tsa-14", "tsa-15", "tsa-17", "tsa-20",
        "tsa-22", "tsa-25", "tsa-27", "tsa-30", "tsa-31", "tsa-38", "tsa-43",
    ):
        contract = model_contracts.load_contract(slug)
        assert contract["status"] == "canonical"
        declaration = contract["canonical"]["regeneration_rebuild"]
        assert declaration["builder"] in rebuild.BUILDERS
        assert (PORTAL / declaration["assumptions_file"]).is_file()
        assert "lane_generated" not in contract["status"]


def test_curve_cmai_and_treatment_min_age_match_patchworks_rule() -> None:
    # Yield is low at first and reaches 8000 at age 80, then flattens: CMAI
    # peaks at age 80 and the Patchworks CC minimum age is CMAI - 20 = 60.
    points = [
        CurvePoint(curve_id=1, x=0.0, y=0.0),
        CurvePoint(curve_id=1, x=10.0, y=1.0),
        CurvePoint(curve_id=1, x=80.0, y=8000.0),
        CurvePoint(curve_id=1, x=120.0, y=8000.0),
    ]
    assert curve_sync.curve_cmai_age(points) == 80
    assert curve_sync.treatment_min_age(points) == 60


def test_rebuilt_datasets_have_treatment_ages_derived_from_their_curves() -> None:
    root = DATASET
    if not root.is_dir():
        pytest.skip("consistent instance bundle not available")
    for code in (
        "02", "04", "10", "14", "15", "17", "20", "22", "25", "27", "30",
        "31", "38", "43",
    ):
        dataset = root / f"tsa-{code}" / "ws4" / "build" / "compiled-tsr"
        if not dataset.is_dir():
            pytest.skip(f"missing dataset {dataset}")
        treatments = pd.read_parquet(dataset / "treatments.parquet")
        tracks = pd.read_parquet(dataset / "tracks.parquet")
        features = pd.read_parquet(dataset / "features.parquet")
        curves = pd.read_parquet(dataset / "curves.parquet")
        names = tracks.set_index("track_id")["name"].astype(str)
        yield_ids = (
            features[features["label"] == "feature.Yield.managed.Total"]
            .set_index("track_id")["curve_id"]
            .astype(int)
            .to_dict()
        )
        expected: dict[int, int] = {}
        for track_id, name in names.items():
            if "ORIGIN(planted)" not in name or "RETENTION(0)" not in name:
                continue
            curve_id = int(yield_ids[int(track_id)])
            rows = curves[curves["curve_id"] == curve_id].sort_values("x")
            points = [
                CurvePoint(curve_id=curve_id, x=float(row.x), y=float(row.y))
                for row in rows.itertuples(index=False)
            ]
            au = int(name.split("AU(")[1].split(")")[0])
            expected[au] = curve_sync.treatment_min_age(points)
        crosswalk_path = root / f"tsa-{code}" / "provenance" / "tsr_regeneration" / "crosswalk.json"
        published = {}
        if crosswalk_path.is_file():
            for item in json.loads(crosswalk_path.read_text(encoding="utf-8")):
                if item.get("minimum_harvest_age") is not None:
                    published[int(item["au_id"])] = int(item["minimum_harvest_age"])
        for row in treatments.itertuples(index=False):
            name = names.loc[int(row.track_id)]
            au = int(name.split("AU(")[1].split(")")[0])
            target = published.get(au, expected[au])
            assert int(row.begin) == target, (code, au, row.track_id, row.begin, target)
