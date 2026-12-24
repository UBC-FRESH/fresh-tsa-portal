from __future__ import annotations

import json
from pathlib import Path

import pytest
import yaml

import model_contracts
from scripts import rebuild_tsr_regeneration_bundle as rebuild  # type: ignore[attr-defined]

PORTAL = Path(__file__).resolve().parents[1]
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
        ("build_tsa_17", 24, 24),
        ("build_tsa_22", 69, 69),
        ("build_tsa_25", 9, 9),
        ("build_tsa_30", 48, 48),
    ],
)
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


def test_tsa_04_multi_method_regime_weights_sum_to_one() -> None:
    _rows, crosswalk = rebuild.build_tsa_04()
    multi = [item for item in crosswalk if len(item["features"]) > 1]
    assert multi
    for item in multi:
        assert sum(fraction for _fid, fraction in item["features"]) == pytest.approx(1.0)


def test_rebuild_requires_a_contract_declaration(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    contract_path = tmp_path / "tsa-99.yaml"
    contract_path.write_text(
        yaml.safe_dump({"slug": "tsa-99", "status": "canonical", "canonical": {}}),
        encoding="utf-8",
    )
    monkeypatch.setattr(model_contracts, "load_contract", lambda slug: yaml.safe_load(contract_path.read_text()))
    with pytest.raises(SystemExit, match="no regeneration_rebuild declaration"):
        rebuild.rebuild("tsa-99", dry_run=True)


def test_all_six_contracts_declare_a_regeneration_builder() -> None:
    for slug in ("tsa-02", "tsa-04", "tsa-17", "tsa-22", "tsa-25", "tsa-30"):
        contract = model_contracts.load_contract(slug)
        assert contract["status"] == "canonical"
        declaration = contract["canonical"]["regeneration_rebuild"]
        assert declaration["builder"] in rebuild.BUILDERS
        assert (PORTAL / declaration["assumptions_file"]).is_file()
        assert "lane_generated" not in contract["status"]
