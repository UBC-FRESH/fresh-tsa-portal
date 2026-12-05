#!/usr/bin/env python3
"""Audit the generated model layers for consistency and staleness.

Checks every bundle, the TSA-facility route matrix, the provincial and local
ladders, the dashboard, and the WS4 route-cost reconciliation.  Writes a JSON
report and a row-level CSV; exits non-zero when any check fails.

Usage:
    python scripts/audit_model_consistency.py
    python scripts/audit_model_consistency.py --base-url http://127.0.0.1:8794
"""

from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
BUNDLES = ROOT / "scenarios/industrial"
PORTFOLIO = ROOT / "data/supply_chain/portfolio"


class Audit:
    def __init__(self) -> None:
        self.rows: list[dict[str, object]] = []

    def check(self, category: str, name: str, ok: bool, detail: str, value=None, expected=None) -> None:
        self.rows.append(
            {
                "category": category,
                "check": name,
                "status": "pass" if ok else "fail",
                "detail": detail,
                "value": value,
                "expected": expected,
            }
        )

    @property
    def ok(self) -> bool:
        return all(row["status"] == "pass" for row in self.rows)


def _bundle_checks(audit: Audit) -> None:
    bundles = sorted(BUNDLES.glob("tsa-[0-9][0-9]"))
    audit.check("bundles", "bundle_count", len(bundles) == 37, f"{len(bundles)} bundles", len(bundles), 37)
    total_pairs = 0
    for bundle in bundles:
        name = bundle.name
        summary_path = bundle / "summary.json"
        routes_path = bundle / "block_routes.csv"
        allocation_path = bundle / "road_network/route_cost_allocation.csv"
        config_path = bundle / "route.yaml"
        ok = all(
            path.is_file()
            for path in (summary_path, routes_path, allocation_path, config_path)
        )
        audit.check("bundles", f"{name}: files", ok, "summary, block routes, allocation, route config")
        if not ok:
            continue
        summary = json.loads(summary_path.read_text())
        audit.check(
            "bundles",
            f"{name}: summary allocation",
            summary.get("ws4_route_cost_allocation") == "road_network/route_cost_allocation.csv",
            str(summary.get("ws4_route_cost_allocation")),
        )
        routes = pd.read_csv(routes_path)
        allocation = pd.read_csv(allocation_path)
        required_routes = {"block_id", "facility", "build_cost_per_m3", "maintain_cost_per_m3", "haul_cost_per_m3"}
        required_allocation = {"block_id", "destination", "volume_m3", "build_cost_cad", "maintain_cost_cad", "haul_cost_per_m3"}
        audit.check(
            "bundles",
            f"{name}: columns",
            required_routes <= set(routes.columns) and required_allocation <= set(allocation.columns),
            "required route and allocation columns",
        )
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
        build_res = (
            merged["build_cost_cad"]
            - merged["build_cost_per_m3_lp"] * merged["volume_m3"]
        ).abs().max()
        maintain_res = (
            merged["maintain_cost_cad"]
            - merged["maintain_cost_per_m3_lp"] * merged["volume_m3"]
        ).abs().max()
        haul_res = (
            merged["haul_cost_per_m3"] - merged["haul_cost_per_m3_lp"]
        ).abs().max()
        audit.check(
            "bundles",
            f"{name}: allocation rates",
            max(build_res, maintain_res, haul_res) < 1e-6,
            f"build={build_res:.3g}, maintain={maintain_res:.3g}, haul={haul_res:.3g}",
        )
        config = yaml.safe_load(config_path.read_text()) or {}
        route = config.get("route", {})
        kinds = {str(account.get("kind")) for account in config.get("route_accounts", [])}
        audit.check(
            "bundles",
            f"{name}: WS4 allocation config",
            route.get("cost_allocation") == "road_network/route_cost_allocation.csv"
            and {"allocated_build", "allocated_maintain", "allocated_haul"} <= kinds,
            f"cost_allocation={route.get('cost_allocation')}, kinds={sorted(kinds)}",
        )
        total_pairs += len(allocation)
    audit.check("bundles", "allocation_pairs", total_pairs > 10_000, f"{total_pairs} block-facility rows", total_pairs, ">10000")


def _matrix_checks(audit: Audit) -> None:
    path = PORTFOLIO / "tsa_facility_routes.json"
    payload = json.loads(path.read_text())
    audit.check(
        "matrix",
        "rows",
        payload.get("rows") == 5_624 and payload.get("real_graph_rows") == 5_624,
        f"rows={payload.get('rows')}, real={payload.get('real_graph_rows')}",
    )
    audit.check(
        "matrix",
        "fallbacks",
        payload.get("total_fallback_rows") == 0,
        str(payload.get("total_fallback_rows")),
        0,
    )
    residual = abs(
        float(payload.get("route_potential_build_cad", 0.0))
        - float(payload.get("path_union_potential_build_cad", 0.0))
    )
    audit.check("matrix", "build reconciliation", residual < 1e-6, f"residual={residual:.3g}")
    frame = pd.read_csv(PORTFOLIO / "tsa_facility_routes.csv", dtype={"tsa": str})
    required = {"haul_cost_per_m3", "build_cost_per_m3", "maintain_cost_per_m3", "road_cost_per_m3"}
    residual = (
        frame["road_cost_per_m3"]
        - frame["build_cost_per_m3"]
        - frame["maintain_cost_per_m3"]
    ).abs().max()
    audit.check(
        "matrix",
        "cost columns",
        required <= set(frame.columns) and residual < 1e-9,
        f"rows={len(frame)}, road-component residual={residual:.3g}",
    )


def _ladder_checks(audit: Audit) -> None:
    calibration = json.loads((PORTFOLIO / "ladder_calibration.json").read_text())
    published = {
        int(row["level_pct"]): float(row["published_profit_drop"])
        for row in calibration["levels"]
    }
    ladder = pd.read_csv(PORTFOLIO / "wtp_qp_profit_drop.csv")
    rows = {int(row.level_pct): row for row in ladder.itertuples(index=False)}
    audit.check(
        "ladder",
        "levels",
        set(rows) >= set(published),
        f"levels={sorted(rows)}",
    )
    previous = -1.0
    for level, target in published.items():
        row = rows.get(level)
        if row is None:
            audit.check("ladder", f"level {level}", False, "missing")
            continue
        drop = float(row.profit_drop_vs_50)
        ok = abs(drop) < 1.0 if target == 0 else abs(drop / target - 1.0) < 0.01
        audit.check(
            "ladder",
            f"level {level} drop",
            ok and drop >= previous,
            f"drop={drop:.3f}, target={target:.3f}",
            drop,
            target,
        )
        previous = drop
    bau = rows.get(50)
    if bau is not None:
        audit.check(
            "ladder",
            "BAU harvest",
            abs(float(bau.harvest_m3) / 22_500_000.0 - 1.0) < 0.001,
            f"{float(bau.harvest_m3):.1f} m3",
        )
    calibration_meta = json.loads((PORTFOLIO / "wtp_recalibration.json").read_text())
    audit.check(
        "ladder",
        "recalibration accepted",
        calibration_meta.get("accepted", {}).get("accepted") is True,
        str(calibration_meta.get("deviations_pct")),
    )


def _local_checks(audit: Audit) -> None:
    reference = pd.read_csv(
        PORTFOLIO / "local_ladder_reference.csv", dtype={"tsa": str}
    )
    reference["tsa"] = reference["tsa"].str.zfill(2)
    current = pd.read_csv(PORTFOLIO / "wtp_qp_local_profit_drop.csv", dtype={"tsa": str})
    current["tsa"] = current["tsa"].str.zfill(2)
    ref = reference[reference["tsa"] != "MARGINAL"].set_index("tsa")["drop"]
    cur = current[current["tsa"] != "MARGINAL"].set_index("tsa")["drop"]
    residual = (cur - ref).abs().max()
    audit.check(
        "local_ladder",
        "TSA reference",
        residual < 1.0,
        f"max residual={residual:.3g} CAD over {len(ref)} TSAs",
    )
    total = float(current["drop"].sum())
    target = float(reference["drop"].sum())
    audit.check(
        "local_ladder",
        "local total",
        abs(total - target) < 1.0,
        f"local sum={total:.3f}, reference={target:.3f}",
    )
    calibration = json.loads((PORTFOLIO / "local_ladder_calibration.json").read_text())
    adjustment_sum = sum(
        float(row["adjustment_cad"]) for row in calibration["tsa_adjustments"]
    ) + float(calibration.get("marginal_adjustment_cad", 0.0))
    audit.check(
        "local_ladder",
        "zero-sum vector",
        abs(adjustment_sum) < 1e-6,
        f"adjustment sum={adjustment_sum:.3g}",
    )


def _dashboard_checks(audit: Audit, base_url: str | None) -> None:
    dashboard = json.loads((ROOT / "data/portal_dashboard.json").read_text())
    scenarios = json.loads((PORTFOLIO / "wtp_scenarios.json").read_text())
    bau = float(scenarios["bau_reference"]["net_revenue"])
    final = float(scenarios["nonlinear_goal_program"]["scenarios"][-1]["net_revenue"])
    drop = float(scenarios["nonlinear_goal_program"]["scenarios"][-1]["profit_drop_vs_50"])
    totals = dashboard.get("totals", {})
    for key, expected in (("net_50", bau), ("net_75", final), ("profit_drop", drop)):
        value = float(totals.get(key, 0.0))
        audit.check(
            "dashboard",
            key,
            abs(value - expected) < 1.0,
            f"{key}={value:.3f}, ladder={expected:.3f}",
        )
    if not base_url:
        return
    try:
        import requests

        response = requests.get(base_url.rstrip("/") + "/api/dashboard", timeout=60)
        response.raise_for_status()
        live = response.json()
        audit.check(
            "live_api",
            "dashboard",
            abs(float(live["totals"]["net_50"]) - bau) < 1.0
            and abs(float(live["totals"]["profit_drop"]) - drop) < 1.0,
            "dashboard totals match ladder",
        )
        response = requests.post(
            base_url.rstrip("/") + "/api/scenario-lab/solve", json={}, timeout=120
        )
        response.raise_for_status()
        solve = response.json()
        audit.check(
            "live_api",
            "scenario lab",
            abs(float(solve["totals"]["net_bau"]) - bau) < 1.0
            and abs(float(solve["totals"]["profit_drop"]) - drop) < 1.0,
            "Scenario Lab totals match ladder",
        )
        audit.check(
            "live_api",
            "local ladder",
            len(solve.get("tsas", [])) == 37 and bool(solve.get("ladder")),
            "37 TSA rows and ladder payload",
        )
    except Exception as error:  # pragma: no cover - depends on a live server
        audit.check("live_api", "reachable", False, str(error))


def _ws4_checks(audit: Audit) -> None:
    path = PORTFOLIO / "ws4_route_reconciliation.json"
    payload = json.loads(path.read_text())
    audit.check(
        "ws4",
        "reconciliation flags",
        all(
            payload.get(key) is True
            for key in (
                "all_rates_match",
                "all_accounts_match",
                "no_duplicate_allocations",
                "allocated_costs_not_physical_segment_repeats",
            )
        ),
        "rates, accounts, allocation uniqueness, and physical repeat checks",
    )
    for level in payload.get("levels", []):
        for name, value in level.get("rates", {}).items():
            audit.check(
                "ws4",
                f"level {level['level_pct']} {name}",
                float(value["max_abs"]) < 1e-6,
                f"max_abs={value['max_abs']:.3g}",
            )
        for key in (
            "build_account_residual_cad",
            "maintain_account_residual_cad",
            "haul_account_residual_cad",
        ):
            audit.check(
                "ws4",
                f"level {level['level_pct']} {key}",
                abs(float(level[key])) < 1e-6,
                f"residual={level[key]:.3g}",
            )


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--base-url", help="Optional live portal base URL.")
    parser.add_argument(
        "--out",
        type=Path,
        default=PORTFOLIO / "model_consistency.json",
    )
    args = parser.parse_args()
    audit = Audit()
    _bundle_checks(audit)
    _matrix_checks(audit)
    _ladder_checks(audit)
    _local_checks(audit)
    _dashboard_checks(audit, args.base_url)
    _ws4_checks(audit)
    payload = {
        "schema": "fresh.supply_chain.model_consistency.v1",
        "generated_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "ok": audit.ok,
        "checks": audit.rows,
        "summary": {
            "checks": len(audit.rows),
            "passed": sum(1 for row in audit.rows if row["status"] == "pass"),
            "failed": sum(1 for row in audit.rows if row["status"] == "fail"),
        },
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(payload, indent=2) + "\n")
    pd.DataFrame(audit.rows).to_csv(args.out.with_suffix(".csv"), index=False)
    print(json.dumps(payload["summary"], indent=2))
    return 0 if audit.ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
