from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "data" / "qa_report.json"


def _report() -> dict:
    return json.loads(REPORT.read_text(encoding="utf-8"))


def test_qa_report_uses_current_contract() -> None:
    payload = _report()
    summary = payload["summary"]
    assert summary["instances"] == 37
    assert summary["valid"] == 37
    assert summary["validated"] == 35
    assert summary["screening"] == 2
    assert summary["aac_mismatch"] == 0

    rows = {str(row["code"]).zfill(2): row for row in payload["instances"]}
    assert len(rows) == 37
    assert all(row.get("flags") is not None for row in rows.values())

    for code in ("46", "47"):
        row = rows[code]
        assert row["tier"] == "screening"
        assert row["schedule_kind"] == "screening_plan"
        assert row["horizon_years"] == 10
        assert row["dataset"].endswith("compiled-spatial")
        assert row["geometry_coverage_pct"] == 100
        assert row["harvest_aac_ratio"] == 1.0
        assert row["termination"] == "optimal"

    assert rows["03"]["instance_aac_m3"] == rows["03"]["catalog_aac_m3"] == 833268
    assert "instance/catalog AAC mismatch" not in rows["03"]["flags"]
    assert not any(
        "not optimized" in flag
        for row in rows.values()
        for flag in (row.get("flags") or [])
    )


def test_qa_report_uses_run_horizon() -> None:
    rows = {str(row["code"]).zfill(2): row for row in _report()["instances"]}
    assert rows["01"]["horizon_years"] == 200
    assert rows["15"]["horizon_years"] == 100
    assert rows["46"]["horizon_years"] == 10
    assert rows["47"]["horizon_years"] == 10


def test_ending_inventory_is_a_formulation_not_a_gate() -> None:
    rows = {str(row["code"]).zfill(2): row for row in _report()["instances"]}
    # Every instance now carries the stock-NDY formulation over its final five
    # periods; the legacy final-stock floor is retired.
    for code, row in rows.items():
        ending = row["ending_inventory"]
        assert ending["formulation"] == "stock_ndy", code
        assert ending["file"] == "base_case_ndy_stock.yaml", code
        assert ending["flow_end_period"] - ending["flow_start_period"] == 4, code
    assert rows["23"]["ending_inventory"]["flow_start_period"] == 16
    assert rows["23"]["ending_inventory"]["flow_end_period"] == 20
    assert rows["29"]["ending_inventory"]["flow_start_period"] == 16
    assert rows["46"]["ending_inventory"]["flow_start_period"] == 6
    assert rows["46"]["ending_inventory"]["flow_end_period"] == 10
    assert not any(
        "capped" in flag
        for row in rows.values()
        for flag in (row.get("flags") or [])
    )
