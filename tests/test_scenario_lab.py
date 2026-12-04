from __future__ import annotations

from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from portal import scenario_lab
from portal.app import app


@pytest.fixture()
def client(tmp_path, monkeypatch):
    monkeypatch.setattr(scenario_lab, "SAVED", tmp_path / "saved.json")
    return TestClient(app)


def test_scenario_lab_page(client):
    response = client.get("/scenario-lab")
    assert response.status_code == 200
    assert "Mandate & Margin Scenario Lab" in response.text
    assert "Run scenario" in response.text
    assert "Harvest mandate" in response.text
    assert len(client.get("/api/scenario-lab/meta").json()["top_mills"]) == 12


def test_default_scenario_matches_bau_ladder(client):
    response = client.post("/api/scenario-lab/solve", json={})
    assert response.status_code == 200
    payload = response.json()
    totals = payload["totals"]
    assert abs(totals["harvest_bau"] - 22_500_000) < 100
    assert abs(totals["net_bau"] - 185_537_528.1) < 10
    assert abs(totals["harvest_scenario"] - 33_731_741.6) < 100
    assert abs(totals["net_scenario"] - (-69_169_258.3)) < 100
    assert abs(totals["profit_drop"] - 254_706_786.4) < 200
    assert len(payload["tsas"]) == 37
    assert len(payload["regions"]) == 8
    assert len(payload["districts"]) == 23


def test_parameter_change_and_cache(client):
    payload = {"harvest_pct": 60, "bid_share": 0.624, "cost_share": 0.38}
    first = client.post("/api/scenario-lab/solve", json=payload)
    assert first.status_code == 200
    assert abs(first.json()["totals"]["harvest_scenario"] - 26_989_894.1) < 100
    second = client.post("/api/scenario-lab/solve", json=payload)
    assert second.status_code == 200
    assert second.json()["cached"] is True


def test_save_list_delete(client, tmp_path):
    response = client.post(
        "/api/scenario-lab/save",
        json={"name": "test 60", "params": {"harvest_pct": 60}},
    )
    assert response.status_code == 200
    scenario_id = response.json()["id"]
    saved = client.get("/api/scenario-lab/saved").json()["scenarios"]
    assert len(saved) == 1
    assert saved[0]["name"] == "test 60"
    removed = client.delete(f"/api/scenario-lab/saved/{scenario_id}")
    assert removed.status_code == 200
    assert removed.json()["removed"] is True
    assert client.get("/api/scenario-lab/saved").json()["scenarios"] == []


def test_infeasible_capacity_returns_400(client):
    response = client.post(
        "/api/scenario-lab/solve",
        json={"harvest_pct": 75, "capacity_multiplier": 0.5},
    )
    assert response.status_code == 400
    assert "infeasible" in response.json()["detail"].lower()


def test_compare_three_saved_scenarios(client):
    ids = []
    for pct, name in ((50, "50 percent"), (60, "60 percent"), (75, "75 percent")):
        response = client.post(
            "/api/scenario-lab/save",
            json={"name": name, "params": {"harvest_pct": pct}},
        )
        assert response.status_code == 200
        ids.append(response.json()["id"])
    saved = client.get("/api/scenario-lab/saved").json()["scenarios"]
    assert len(saved) == 3
    compared = client.post("/api/scenario-lab/compare", json={"ids": ids})
    assert compared.status_code == 200
    rows = compared.json()["scenarios"]
    assert [row["name"] for row in rows] == ["50 percent", "60 percent", "75 percent"]
    assert abs(rows[0]["totals"]["harvest_scenario"] - 22_500_000) < 100
    assert abs(rows[1]["totals"]["harvest_scenario"] - 26_989_894.1) < 100
    assert abs(rows[2]["totals"]["harvest_scenario"] - 33_731_747.2) < 100


def test_mill_class_closure_changes_result(client):
    baseline = client.post("/api/scenario-lab/solve", json={}).json()["totals"]
    closed = client.post(
        "/api/scenario-lab/solve",
        json={"closed_classes": ["PAP"]},
    )
    assert closed.status_code == 200
    payload = closed.json()
    totals = payload["totals"]
    assert payload["params"]["closed_classes"] == ["PAP"]
    assert abs(totals["harvest_scenario"] - baseline["harvest_scenario"]) < 5000
    assert abs(totals["net_scenario"] - baseline["net_scenario"]) > 100_000
    assert abs(totals["profit_drop"] - baseline["profit_drop"]) > 100_000
    assert totals["active_mills_scenario"] < baseline["active_mills_scenario"]
    assert len(payload["tsas"]) == 37


def test_large_individual_mill_closure_changes_result(client):
    meta = client.get("/api/scenario-lab/meta").json()
    mill = meta["top_mills"][0]["facility_id"]
    baseline = client.post("/api/scenario-lab/solve", json={}).json()["totals"]
    closed = client.post(
        "/api/scenario-lab/solve",
        json={"closed_mills": [mill]},
    )
    assert closed.status_code == 200
    payload = closed.json()
    totals = payload["totals"]
    assert payload["params"]["closed_mills"] == [mill]
    assert abs(totals["harvest_scenario"] - baseline["harvest_scenario"]) < 5000
    assert abs(totals["net_scenario"] - baseline["net_scenario"]) > 10_000
    assert totals["active_mills_scenario"] < baseline["active_mills_scenario"]
    assert len(payload["regions"]) == 8


def test_recalibrated_default_stays_within_one_percent_of_published_ladder(client):
    totals = client.post("/api/scenario-lab/solve", json={}).json()["totals"]
    assert abs(totals["harvest_bau"] - 22_500_000) / 22_500_000 < 1e-3
    assert abs(totals["net_bau"] - 186_161_930.5) / 186_161_930.5 < 0.01
    assert abs(totals["profit_drop"] - 254_884_777.6) / 254_884_777.6 < 0.01


def test_default_uses_the_real_tranche_supply(client):
    payload = client.post("/api/scenario-lab/solve", json={}).json()
    bau = payload["bau_summary"]
    scenario = payload["scenario_summary"]
    assert bau["marginal_tranches"]
    assert len(scenario["marginal_tranches"]) >= 2
    assert abs(sum(row["volume_m3"] for row in bau["marginal_tranches"]) - payload["totals"]["marginal_bau"]) < 1
    assert abs(sum(row["volume_m3"] for row in scenario["marginal_tranches"]) - payload["totals"]["marginal_scenario"]) < 1
    assert abs(payload["totals"]["marginal_scenario"] - 310_000.0) < 1
    assert payload["totals"]["marginal_scenario"] > payload["totals"]["marginal_bau"]


def test_legacy_marginal_source_changes_result(client):
    baseline = client.post("/api/scenario-lab/solve", json={}).json()
    legacy = client.post(
        "/api/scenario-lab/solve",
        json={"marginal_source": "legacy"},
    )
    assert legacy.status_code == 200
    payload = legacy.json()
    assert payload["params"]["marginal_source"] == "legacy"
    assert abs(payload["totals"]["harvest_scenario"] - baseline["totals"]["harvest_scenario"]) < 5000
    assert abs(payload["totals"]["net_bau"] - baseline["totals"]["net_bau"]) > 100_000
    assert payload["totals"]["marginal_bau"] > baseline["totals"]["marginal_bau"]
    assert payload["totals"]["marginal_scenario"] > baseline["totals"]["marginal_scenario"]
    assert len(payload["tsas"]) == 37
