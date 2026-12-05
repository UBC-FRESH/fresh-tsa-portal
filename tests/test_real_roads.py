from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]


def test_okanagan_has_real_dra_road_bundle():
    summary = json.loads(
        (ROOT / "scenarios/industrial/tsa-22/summary.json").read_text()
    )
    assert "DRA/FTEN" in summary["road_source"]
    assert summary["existing_segments"] > 1000
    assert summary["potential_segments"] > 0
    assert summary["mills"] >= 10
    assert (ROOT / "scenarios/industrial/tsa-22/road_network/spurs.csv").is_file()


def test_real_marginal_supply_layer_is_documented():
    payload = json.loads(
        (ROOT / "data/supply_chain/portfolio/real_marginal_supply.json").read_text()
    )
    assert payload["tsas"] == 37
    assert payload["total_marginal_volume_m3"] > 1_000_000
    assert payload["m0_used"] > 0
    assert payload["k_anchored"] > 0
    assert "NTHLB" in payload["method"]


def test_kamloops_and_mackenzie_have_real_road_bundles():
    for tsa in (11, 16):
        summary = json.loads(
            (ROOT / f"scenarios/industrial/tsa-{tsa:02d}/summary.json").read_text()
        )
        assert "DRA/FTEN" in summary["road_source"]
        assert summary["existing_segments"] > 0
        assert summary["potential_segments"] > 0


def test_arrow_and_williams_lake_have_real_road_bundles():
    for tsa in (1, 29):
        summary = json.loads(
            (ROOT / f"scenarios/industrial/tsa-{tsa:02d}/summary.json").read_text()
        )
        assert "DRA/FTEN" in summary["road_source"]
        assert summary["existing_segments"] > 0
        assert summary["potential_segments"] > 0


def test_fort_nelson_has_tsa_wide_roads():
    summary = json.loads(
        (ROOT / "scenarios/industrial/tsa-08/summary.json").read_text()
    )
    assert summary["road_scope"] == "TSA boundary"
    assert summary["linkage_scope"] == "40-block demand sample"
    assert summary["existing_segments"] > 0
    assert summary["potential_segments"] > 0
    facilities = (
        ROOT / "scenarios/industrial/tsa-08/facilities.csv"
    ).read_text().count("\n") - 1
    assert summary["mills"] == facilities
    assert (ROOT / "scenarios/industrial/tsa-08/road_network/spurs.csv").is_file()


def test_recalibrated_marginal_layer_matches_published_ladder():
    payload = json.loads(
        (ROOT / "data/supply_chain/portfolio/marginal_supply.json").read_text()
    )
    assert payload["model"] == "real_nthlb_tranches"
    assert payload["source"].endswith("real_marginal_supply.csv")
    assert payload["tranche_count"] == 37
    assert payload["tranche_cap_m3"] == 50_000.0
    assert abs(payload["unconstrained_marginal_m3"] - 50_000.0) < 1
    assert abs(payload["unconstrained_net_revenue"] - 101_250_157.4) < 1
    assert abs(payload["profit_drop"] / 254_884_777.6 - 1) < 0.01
    assert payload["calibration"]["bid_share"] == 0.624
    assert payload["calibration"]["cost_share"] == 0.44


def test_all_generic_bundles_have_real_road_networks():
    summaries = []
    for path in sorted(
        (ROOT / "scenarios/industrial").glob("tsa-[0-9][0-9]/summary.json")
    ):
        if path.parent.name in {"tsa-23", "tsa-27"}:
            continue
        summaries.append(json.loads(path.read_text()))
    assert len(summaries) == 35
    real = [
        row
        for row in summaries
        if row.get("road_source", "").startswith("real DRA/FTEN")
    ]
    potential = [
        row for row in summaries if "potential-only" in row.get("road_source", "")
    ]
    assert len(real) + len(potential) == 35
    assert len(real) == 35
    assert len(potential) == 0
    assert all(row.get("segments", 0) > 0 for row in summaries)
    assert all(row.get("road_scope") == "TSA boundary" for row in summaries)
    assert all(row.get("linkage_scope") == "40-block demand sample" for row in summaries)
    assert all(row.get("network") == row.get("road_source") for row in summaries)


def test_dashboard_reports_the_real_road_rollout():
    payload = json.loads(
        (ROOT / "data/portal_dashboard.json").read_text()
    )
    roads = payload["roads"]
    assert roads["real_road_bundles"] == 35
    assert roads["potential_only_bundles"] <= 3
    assert roads["strategic_bundles"] == 0
    assert roads["real_route_bundles"] >= 33
    assert roads["real_route_pairs"] > 11_000
    assert roads["fallback_route_pairs"] == 0
    assert roads["bridge_route_pairs"] > 0
    assert roads["generic_segments"] > 170_000
    assert payload["totals"]["road_segments"] > 700_000


def test_all_real_road_bundles_are_block_to_mill_connected():
    payload = json.loads(
        (ROOT / "data/supply_chain/portfolio/road_validation.json").read_text()
    )
    assert payload["bundles"] == 37
    assert payload["blocks_checked"] > 1_400
    assert payload["blocks_connected"] == payload["blocks_checked"]
    assert payload["all_connected"] is True
    assert payload["failures"] == []


def test_wtp_recalibration_accepts_the_published_pair():
    payload = json.loads(
        (ROOT / "data/supply_chain/portfolio/wtp_recalibration.json").read_text()
    )
    accepted = payload["accepted"]
    assert accepted["bid_share"] == 0.624
    assert accepted["cost_share"] == 0.44
    assert accepted["accepted"] is True
    assert abs(accepted["unconstrained_bau_pct_of_45m"] - 50.0) <= 0.1
    assert abs(payload["deviations_pct"]["profit_drop"]) < 1.0
    assert payload["deviations_pct"]["bau_net"] < -0.2
    assert payload["model"] == "real_nthlb_tranches"
    assert payload["tranche_count"] == 37
    assert payload["tranche_cap_m3"] == 50_000.0
    assert abs(accepted["marginal_75_m3"] - 50_000.0) < 1


def test_real_block_routes_are_used_by_the_industrial_lp():
    summaries = []
    for path in sorted(
        (ROOT / "scenarios/industrial").glob("tsa-[0-9][0-9]/summary.json")
    ):
        if path.parent.name in {"tsa-23", "tsa-27"}:
            continue
        payload = json.loads(path.read_text())
        if "block_routes_source" in payload:
            summaries.append(payload)
    assert len(summaries) == 35
    assert all(
        row["block_routes_source"].startswith("real")
        for row in summaries
    )
    assert sum(row["block_route_graph_pairs"] for row in summaries) > 11_000
    assert sum(row["block_route_fallback_pairs"] for row in summaries) < 500
    for path in sorted(
        (ROOT / "scenarios/industrial").glob("tsa-[0-9][0-9]/block_routes.csv")
    ):
        if path.parent.name in {"tsa-23", "tsa-27"}:
            continue
        routes = pd.read_csv(path)
        assert {"block_id", "facility", "distance_km", "route_source"} <= set(routes.columns)
        assert routes["route_source"].isin(["real_graph", "real_graph_plus_bridge"]).any()


def test_tsa23_and_tsa27_use_the_uniform_tsa_pipeline():
    for tsa in (23, 27):
        summary = json.loads(
            (ROOT / f"scenarios/industrial/tsa-{tsa}/summary.json").read_text()
        )
        assert summary["road_source"].startswith("real DRA/FTEN")
        assert summary["road_scope"] == "TSA boundary"
        assert summary["existing_segments"] > 0
        assert summary["block_routes_source"].startswith("real DRA/FTEN")
        assert summary["block_route_graph_pairs"] == 400
        assert summary["block_route_fallback_pairs"] == 0


def test_former_potential_only_tsas_have_real_roads():
    for tsa in (4, 8, 43):
        summary = json.loads(
            (ROOT / f"scenarios/industrial/tsa-{tsa:02d}/summary.json").read_text()
        )
        assert summary["road_scope"] == "TSA boundary"
        assert summary["existing_segments"] > 0
        assert summary["road_source"].startswith("real DRA/FTEN")


def test_road_coverage_audit_covers_all_tsas():
    import pandas as pd

    root = Path(__file__).resolve().parents[1]
    payload = json.loads(
        (root / "data/supply_chain/portfolio/road_coverage_audit.json").read_text()
    )
    assert payload["tsas"] == 37
    assert payload["total_dra_km"] > 700_000
    assert payload["included_dra_km"] > 600_000
    assert payload["bundle_existing_km"] > 900_000
    assert "resource" in payload["rule"]
    frame = pd.read_csv(
        root / "data/supply_chain/portfolio/road_coverage_audit.csv",
        dtype={"tsa": str},
    )
    assert len(frame) == 37
    assert (frame["retention_pct"] > 90).all()
    assert (frame["dra_excluded_class_km"] >= 0).all()
