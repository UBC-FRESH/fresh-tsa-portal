from __future__ import annotations

from pathlib import Path

import pandas as pd
import pytest
from fastapi.testclient import TestClient

from portal import scenario_lab
from portal.app import app

ROOT = Path(__file__).resolve().parents[1]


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
    assert abs(totals["harvest_bau"] - 22_500_000) < 5_000
    assert abs(totals["net_bau"] - 163_392_639.8) < 10
    assert abs(totals["harvest_scenario"] - 33_729_146.0) < 100
    assert abs(totals["net_scenario"] - (-91_492_135.0)) < 100
    assert abs(totals["profit_drop"] - 254_884_775.0) < 200
    assert len(payload["tsas"]) == 37
    assert len(payload["regions"]) == 8
    assert len(payload["districts"]) == 23


def test_parameter_change_and_cache(client):
    payload = {"harvest_pct": 60, "bid_share": 0.624, "cost_share": 0.188}
    first = client.post("/api/scenario-lab/solve", json=payload)
    assert first.status_code == 200
    assert abs(first.json()["totals"]["harvest_scenario"] - 26_990_223.4) < 100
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
    assert abs(rows[0]["totals"]["harvest_scenario"] - 22_496_804.1) < 5_000
    assert abs(rows[1]["totals"]["harvest_scenario"] - 26_990_223.4) < 5_000
    assert abs(rows[2]["totals"]["harvest_scenario"] - 33_729_146.0) < 5_000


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
    assert abs(totals["net_scenario"] - baseline["net_scenario"]) > 50_000
    assert abs(totals["profit_drop"] - baseline["profit_drop"]) > 50_000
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
    assert len(payload["regions"]) == 8


def test_default_route_matrix_preserves_bau_volume_and_drop(client):
    payload = client.post("/api/scenario-lab/solve", json={}).json()
    totals = payload["totals"]
    assert abs(totals["harvest_bau"] - 22_500_000) / 22_500_000 < 1e-3
    assert abs(totals["profit_drop"] - 254_884_777.6) / 254_884_777.6 < 0.01
    assert payload["route_matrix"]["real_graph_rows"] > 4_000
    assert payload["route_matrix"]["fallback_rows"] == 0


def test_default_uses_the_real_tranche_supply(client):
    payload = client.post("/api/scenario-lab/solve", json={}).json()
    bau = payload["bau_summary"]
    scenario = payload["scenario_summary"]
    assert bau["marginal_tranches"]
    assert len(scenario["marginal_tranches"]) >= 1
    assert all(
        row["volume_m3"] <= 50_000.0 + 1e-6
        for row in scenario["marginal_tranches"]
    )
    assert abs(sum(row["volume_m3"] for row in bau["marginal_tranches"]) - payload["totals"]["marginal_bau"]) < 1
    assert abs(sum(row["volume_m3"] for row in scenario["marginal_tranches"]) - payload["totals"]["marginal_scenario"]) < 1
    assert abs(payload["totals"]["marginal_scenario"] - 50_000.0) < 1
    assert abs(payload["totals"]["marginal_bau"] - 50_000.0) < 1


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


def test_scenario_lab_uses_the_full_tsa_route_matrix(client):
    source = (Path(__file__).resolve().parents[1] / "portal/scenario_lab.py").read_text()
    assert "CIRCUITY" not in source
    assert "np.hypot" not in source
    payload = client.post("/api/scenario-lab/solve", json={}).json()
    matrix = payload["route_matrix"]
    assert matrix["tsas"] == 37
    assert matrix["facilities"] == 152
    assert matrix["rows"] == 37 * 152
    assert matrix["real_graph_rows"] == 5_624
    assert matrix["euclidean_fallback_rows"] == 0
    assert matrix["portfolio_fallback_rows"] == 0
    assert matrix["total_fallback_rows"] == 0


def test_route_matrix_is_complete():
    import pandas as pd

    root = Path(__file__).resolve().parents[1]
    matrix = pd.read_csv(
        root / "data/supply_chain/portfolio/tsa_facility_routes.csv",
        dtype={"tsa": str},
    )
    assert len(matrix) == 37 * 152
    assert matrix["tsa"].nunique() == 37
    assert matrix["facility"].nunique() == 152
    assert not matrix.duplicated(["tsa", "facility"]).any()
    assert (matrix["distance_km"] > 0).all()
    assert (matrix["road_cost_per_m3"] >= 0).all()
    assert set(matrix["route_source"]) == {"real_graph_plus_bridge"}


def test_ladder_matches_published_profit_drops(client):
    published = {
        50: 0.0,
        55: 11_348_491.5,
        60: 46_844_951.9,
        65: 102_302_779.8,
        70: 176_181_169.6,
        75: 254_884_777.6,
    }
    rows = {}
    for level in published:
        response = client.post(
            "/api/scenario-lab/solve", json={"harvest_pct": level}
        )
        assert response.status_code == 200
        rows[level] = response.json()
    previous = -1.0
    for level, target in published.items():
        drop = rows[level]["totals"]["profit_drop"]
        assert abs(drop / target - 1.0) < 0.01 if target else abs(drop) < 1.0
        assert drop >= previous
        previous = drop
    assert rows[75]["scenario_summary"]["ladder_adjustment_per_m3"] == 0.015752


def test_route_cost_breakdown_is_exposed(client):
    payload = client.post("/api/scenario-lab/solve", json={}).json()
    routes = payload["route_costs"]
    assert len(routes) >= 30
    assert {
        "tsa",
        "tsa_name",
        "volume_m3",
        "build_cost_per_m3",
        "maintain_cost_per_m3",
        "haul_cost_per_m3",
        "route_cost_per_m3",
    } <= set(routes[0])
    for row in routes:
        assert (
            abs(
                row["route_cost_per_m3"]
                - row["build_cost_per_m3"]
                - row["maintain_cost_per_m3"]
                - row["haul_cost_per_m3"]
            )
            < 1e-9
        )
        assert row["volume_m3"] > 0
    assert any(
        abs(row["route_cost_per_m3"] - row["haul_cost_per_m3"]) > 1e-6
        for row in routes
    )


def test_build_and_maintain_multipliers_are_separate(client):
    baseline = client.post("/api/scenario-lab/solve", json={}).json()["totals"]
    build = client.post(
        "/api/scenario-lab/solve", json={"build_multiplier": 1.5}
    ).json()["totals"]
    maintain = client.post(
        "/api/scenario-lab/solve", json={"maintain_multiplier": 1.5}
    ).json()["totals"]
    both = client.post(
        "/api/scenario-lab/solve",
        json={"build_multiplier": 1.5, "maintain_multiplier": 1.5},
    ).json()["totals"]
    legacy = client.post(
        "/api/scenario-lab/solve", json={"road_multiplier": 1.5}
    ).json()["totals"]
    assert build["net_scenario"] < baseline["net_scenario"]
    assert maintain["net_scenario"] < baseline["net_scenario"]
    assert abs(build["net_scenario"] - maintain["net_scenario"]) > 1_000
    assert abs(both["net_scenario"] - legacy["net_scenario"]) < 1e-6
    assert abs(both["profit_drop"] - build["profit_drop"]) > 1_000


def test_ladder_reconciliation_is_exposed(client):
    payload = client.post("/api/scenario-lab/solve", json={}).json()
    ladder = payload["ladder"]
    assert abs(ladder["published_profit_drop"] - 254_884_777.6) < 1
    assert abs(ladder["calibrated_profit_drop"] - 254_884_777.6) < 1
    assert abs(ladder["adjustment_per_m3"] - 0.015752) < 1e-6
    assert abs(ladder["deviation_pct"]) < 0.01
    assert abs(
        ladder["calibrated_net_revenue"]
        - ladder["unadjusted_net_revenue"]
        - ladder["adjustment_cad"]
    ) < 1e-6


def test_local_tsa_ladder_matches_published_reference(client):
    reference = pd.read_csv(
        ROOT / "data/supply_chain/portfolio/local_ladder_reference.csv",
        dtype={"tsa": str},
    )
    reference["tsa"] = reference["tsa"].str.zfill(2)
    ref = reference[reference["tsa"] != "MARGINAL"].set_index("tsa")
    payload = client.post("/api/scenario-lab/solve", json={}).json()
    rows = {row["tsa"]: row for row in payload["tsas"]}
    assert len(rows) == 37
    for tsa, target in ref["drop"].items():
        assert abs(rows[tsa]["profit_drop"] - target) < 1.0, tsa
        assert abs(rows[tsa]["local_ladder_adjustment"]) > 0
    local_sum = sum(row["profit_drop"] for row in payload["tsas"])
    marginal_drop = (
        payload["bau_summary"]["marginal_net_revenue"]
        - payload["scenario_summary"]["marginal_net_revenue"]
    )
    assert abs(local_sum + marginal_drop - payload["totals"]["profit_drop"]) < 1.0
    assert abs(payload["totals"]["profit_drop"] - 254_884_777.6) < 1.0
    # At 50% the local calibration is inactive.
    bau = client.post(
        "/api/scenario-lab/solve", json={"harvest_pct": 50}
    ).json()
    assert all(abs(row["local_ladder_adjustment"]) < 1e-9 for row in bau["tsas"])
