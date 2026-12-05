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
    assert abs(payload["unconstrained_net_revenue"] - 163_392_639.8) < 1
    assert abs(payload["profit_drop"] / 254_884_777.6 - 1) < 0.01
    assert payload["calibration"]["bid_share"] == 0.624
    assert payload["calibration"]["cost_share"] == 0.188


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
    assert accepted["cost_share"] == 0.188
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


def test_block_routes_report_reconciled_route_costs():
    required = {
        "block_id",
        "facility",
        "distance_km",
        "haul_cost_per_m3",
        "build_cost_per_m3",
        "maintain_cost_per_m3",
        "road_cost_per_m3",
        "route_total_cost_per_m3",
        "potential_km",
        "bridge_km",
        "lattice_km",
        "spur_km",
        "segment_count",
        "route_source",
    }
    summaries = 0
    for path in sorted(
        (ROOT / "scenarios/industrial").glob("tsa-[0-9][0-9]/block_routes.csv")
    ):
        routes = pd.read_csv(path)
        assert required <= set(routes.columns), path
        assert (routes[list(required - {"facility", "route_source"})] >= 0).all().all()
        assert (
            routes["road_cost_per_m3"]
            - routes["build_cost_per_m3"]
            - routes["maintain_cost_per_m3"]
        ).abs().max() < 1e-9
        assert (
            routes["route_total_cost_per_m3"]
            - routes["haul_cost_per_m3"]
            - routes["road_cost_per_m3"]
        ).abs().max() < 1e-9
        assert routes["potential_km"].max() > 0
        summary = json.loads((path.parent / "summary.json").read_text())
        reconciliation = summary["block_route_cost_reconciliation"]
        assert abs(reconciliation["potential_build_residual_cad"]) < 1e-3
        assert abs(reconciliation["potential_maintain_residual_cad"]) < 1e-3
        summaries += 1
    assert summaries == 37


def test_tsa_facility_matrix_reports_route_specific_costs():
    payload = json.loads(
        (
            ROOT
            / "data/supply_chain/portfolio/tsa_facility_routes.json"
        ).read_text()
    )
    assert payload["route_potential_build_cad"] > 0
    assert payload["route_potential_maintain_cad"] > 0
    assert abs(
        payload["route_potential_build_cad"]
        - payload["path_union_potential_build_cad"]
    ) < 1.0
    assert abs(
        payload["route_potential_maintain_cad"]
        - payload["path_union_potential_maintain_cad"]
    ) < 1.0
    frame = pd.read_csv(
        ROOT / "data/supply_chain/portfolio/tsa_facility_routes.csv",
        dtype={"tsa": str},
    )
    assert {
        "haul_cost_per_m3",
        "build_cost_per_m3",
        "maintain_cost_per_m3",
        "road_cost_per_m3",
    } <= set(frame.columns)
    assert (
        frame["road_cost_per_m3"]
        - frame["build_cost_per_m3"]
        - frame["maintain_cost_per_m3"]
    ).abs().max() < 1e-9
    assert frame["road_cost_per_m3"].gt(0).all()
    assert frame.groupby("facility")["road_cost_per_m3"].nunique().max() > 1


def test_industrial_lp_summaries_use_route_costs():
    summaries = 0
    for path in sorted(
        (ROOT / "scenarios/industrial").glob("tsa-[0-9][0-9]/summary.json")
    ):
        payload = json.loads(path.read_text())
        if "min_cost" not in payload:
            continue
        for mode in ("min_cost", "max_profit"):
            result = payload[mode]
            assert {"haul_cost", "build_cost", "maintain_cost", "road_cost"} <= set(
                result
            ), (path, mode)
            assert abs(
                result["road_cost"] - result["build_cost"] - result["maintain_cost"]
            ) < 0.11
        summaries += 1
    assert summaries >= 35


def test_ws4_route_cost_allocation_matches_block_routes():
    checked = 0
    for bundle in sorted(
        (ROOT / "scenarios/industrial").glob("tsa-[0-9][0-9]")
    ):
        routes_path = bundle / "block_routes.csv"
        allocation_path = bundle / "road_network/route_cost_allocation.csv"
        summary_path = bundle / "summary.json"
        if not routes_path.is_file() or not summary_path.is_file():
            continue
        summary = json.loads(summary_path.read_text())
        if summary.get("ws4_route_cost_allocation") is None:
            continue
        assert allocation_path.is_file(), bundle
        routes = pd.read_csv(routes_path)
        allocation = pd.read_csv(allocation_path)
        assert {
            "block_id",
            "destination",
            "build_cost_cad",
            "maintain_cost_cad",
            "haul_cost_per_m3",
            "volume_m3",
        } <= set(allocation.columns)
        allocation["facility"] = allocation["destination"].str.removeprefix(
            "destination.mill_"
        )
        merged = allocation.merge(
            routes[
                [
                    "block_id",
                    "facility",
                    "build_cost_per_m3",
                    "maintain_cost_per_m3",
                    "haul_cost_per_m3",
                ]
            ].rename(
                columns={
                    "build_cost_per_m3": "build_cost_per_m3_lp",
                    "maintain_cost_per_m3": "maintain_cost_per_m3_lp",
                    "haul_cost_per_m3": "haul_cost_per_m3_lp",
                }
            ),
            on=["block_id", "facility"],
            validate="one_to_one",
        )
        assert len(merged) == len(routes)
        assert (
            merged["build_cost_cad"]
            - merged["build_cost_per_m3_lp"] * merged["volume_m3"]
        ).abs().max() < 1e-6
        assert (
            merged["maintain_cost_cad"]
            - merged["maintain_cost_per_m3_lp"] * merged["volume_m3"]
        ).abs().max() < 1e-6
        assert (
            merged["haul_cost_per_m3"] - merged["haul_cost_per_m3_lp"]
        ).abs().max() < 1e-9
        checked += 1
    assert checked == 37


def test_ws4_route_reconciliation_is_exact():
    payload = json.loads(
        (
            ROOT
            / "data/supply_chain/portfolio/ws4_route_reconciliation.json"
        ).read_text()
    )
    assert payload["schema"] == "fresh.supply_chain.ws4_route_reconciliation.v1"
    assert payload["all_rates_match"] is True
    assert payload["all_accounts_match"] is True
    assert payload["no_duplicate_allocations"] is True
    assert {row["level_pct"] for row in payload["levels"]} == {50, 75}
    for row in payload["levels"]:
        assert row["pairs"] >= 29
        for name in ("build_cost_cad", "maintain_cost_cad", "haul_cost_per_m3"):
            assert row["rates"][name]["max_abs"] < 1e-9
        assert abs(row["build_account_residual_cad"]) < 1e-6
        assert abs(row["maintain_account_residual_cad"]) < 1e-6
        assert abs(row["haul_account_residual_cad"]) < 1e-6


def test_model_consistency_report_is_clean():
    payload = json.loads(
        (
            ROOT
            / "data/supply_chain/portfolio/model_consistency.json"
        ).read_text()
    )
    assert payload["schema"] == "fresh.supply_chain.model_consistency.v1"
    assert payload["ok"] is True
    assert payload["summary"]["failed"] == 0
    assert payload["summary"]["checks"] >= 200
    categories = {row["category"] for row in payload["checks"]}
    assert {
        "bundles",
        "matrix",
        "ladder",
        "local_ladder",
        "dashboard",
        "ws4",
    } <= categories
