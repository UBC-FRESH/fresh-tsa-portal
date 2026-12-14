#!/usr/bin/env python3
"""Compute the cost and revenue cash flows an operational plan induces.

The plan delivers volume to mills. This script turns that into cash flows:
harvesting cost from the machines the plan schedules, hauling cost from the
committed route table, and mill-gate revenue from the committed mill economics.

Every component carries the source it came from. A component that cannot be
sourced is reported as unavailable with a reason; it is never filled with an
invented number. ``--check`` fails when a component carries a number without a
source.

Usage:
    python scripts/build_cash_flows.py --plan scenarios/operational/tsa-01/offset-0
    python scripts/build_cash_flows.py --plan scenarios/operational/tsa-01/offset-0 --check
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
MACHINE_RATE_SOURCE = "fhops.costing.machine_rates (fhops/data/machine_rates.json)"


def machine_rate(role: str) -> tuple[float, str]:
    """Return the default machine rate for a role and its source.

    Parameters
    ----------
    role : str
        The machine role, for example ``feller_buncher``.

    Returns
    -------
    tuple of float and str
        The rate in dollars per scheduled machine hour, and its source.
    """

    from fhops.costing.machine_rates import compose_default_rental_rate_for_role

    rate, _components = compose_default_rental_rate_for_role(role)
    return float(rate), MACHINE_RATE_SOURCE


def harvesting_cost(plan: Path) -> dict:
    """Return the harvesting cost the plan's schedule induces.

    Parameters
    ----------
    plan : Path
        The operational plan directory.

    Returns
    -------
    dict
        The component record.
    """

    assignments = pd.read_csv(plan / "assignments.csv")
    machines = pd.read_csv(plan / "data" / "machines.csv")
    hours = {str(row.id): float(row.daily_hours) for row in machines.itertuples(index=False)}
    roles = {str(row.id): str(row.role) for row in machines.itertuples(index=False)}

    machine_days = assignments[["machine_id", "day"]].drop_duplicates()
    total = 0.0
    rate_source = ""
    for row in machine_days.itertuples(index=False):
        machine = str(row.machine_id)
        rate, rate_source = machine_rate(roles[machine])
        total += rate * hours[machine]
    return {
        "component": "harvesting",
        "available": True,
        "value_cad": round(total, 2),
        "basis": f"{len(machine_days)} machine-days at the role's default rate times daily hours",
        "source": rate_source,
    }


def mill_records(plan_result: dict, tsa: str) -> list[dict]:
    """Return one record per mill the plan delivers to.

    Parameters
    ----------
    plan_result : dict
        The plan's ``result.json``.
    tsa : str
        Two-digit TSA code.

    Returns
    -------
    list of dict
        Mill id, volume, the facility it maps to, and the route and economics
        rows that apply.
    """

    crosswalk = pd.read_csv(ROOT / "data" / "supply_chain" / "facilities" / "facility_crosswalk.csv")
    routes = pd.read_csv(ROOT / "data" / "supply_chain" / "portfolio" / "tsa_facility_routes.csv")
    routes = routes[routes.tsa.astype(str).str.zfill(2) == tsa]
    economics = pd.read_csv(ROOT / "data" / "supply_chain" / "facilities" / "mill_economics.csv")
    wtp = pd.read_csv(ROOT / "data" / "supply_chain" / "facilities" / "mill_wtp.csv")

    records = []
    for mill_id, volume in plan_result.get("delivered_by_mill_m3", {}).items():
        numeric = int(str(mill_id).replace("MILL-", ""))
        match = crosswalk[crosswalk.bc_mill_id == numeric]
        facility = str(match.iloc[0]["facility"]) if not match.empty else None
        route = routes[routes.facility == facility] if facility else pd.DataFrame()
        facility_id = str(route.iloc[0]["facility_id"]) if not route.empty else None
        economics_row = (
            economics[economics.facility_id == facility_id] if facility_id else pd.DataFrame()
        )
        wtp_row = wtp[wtp.facility_id == facility_id] if facility_id else pd.DataFrame()
        records.append(
            {
                "mill_id": str(mill_id),
                "volume_m3": float(volume),
                "facility": facility,
                "facility_id": facility_id,
                "route": route,
                "economics": economics_row,
                "wtp": wtp_row,
            }
        )
    return records


def hauling_cost(records: list[dict]) -> dict:
    """Return the hauling cost the plan's deliveries induce.

    Parameters
    ----------
    records : list of dict
        The mill records.

    Returns
    -------
    dict
        The component record, with the per-mill detail.
    """

    total = 0.0
    covered = 0.0
    detail = []
    missing = []
    for record in records:
        route = record["route"]
        if route.empty:
            missing.append(record["mill_id"])
            detail.append(
                {
                    "mill_id": record["mill_id"],
                    "volume_m3": record["volume_m3"],
                    "available": False,
                    "reason": "no route row for this TSA and facility",
                }
            )
            continue
        rate = float(route.iloc[0]["haul_cost_per_m3"])
        value = rate * record["volume_m3"]
        total += value
        covered += record["volume_m3"]
        detail.append(
            {
                "mill_id": record["mill_id"],
                "volume_m3": record["volume_m3"],
                "available": True,
                "haul_cost_per_m3": rate,
                "distance_km": float(route.iloc[0]["distance_km"]),
                "value_cad": round(value, 2),
                "source": f"data/supply_chain/portfolio/tsa_facility_routes.csv ({route.iloc[0]['route_source']})",
            }
        )
    if missing and not total:
        return {
            "component": "hauling",
            "available": False,
            "reason": "no mill in the plan has a route row",
            "detail": detail,
        }
    return {
        "component": "hauling",
        "available": True,
        "value_cad": round(total, 2),
        "volume_covered_m3": round(covered, 3),
        "basis": "delivered volume times the route's haul cost per cubic metre",
        "source": "data/supply_chain/portfolio/tsa_facility_routes.csv",
        "detail": detail,
        "mills_without_a_route": missing,
    }


def mill_revenue(records: list[dict]) -> dict:
    """Return the mill-gate revenue the plan's deliveries induce.

    Parameters
    ----------
    records : list of dict
        The mill records.

    Returns
    -------
    dict
        The component record, with the per-mill detail.
    """

    total = 0.0
    covered = 0.0
    detail = []
    missing = []
    for record in records:
        economics = record["economics"]
        wtp = record["wtp"]
        if not economics.empty:
            row = economics.iloc[0]
            rate = float(row["sawlog_net_value_per_m3"])
            basis = "sawlog net value per cubic metre"
            source = f"data/supply_chain/facilities/mill_economics.csv ({row['source']})"
        elif not wtp.empty:
            row = wtp.iloc[0]
            rate = float(row["sawlog_wtp_per_m3"])
            basis = "sawlog willingness to pay per cubic metre"
            source = f"data/supply_chain/facilities/mill_wtp.csv ({row['source']})"
        else:
            missing.append(record["mill_id"])
            detail.append(
                {
                    "mill_id": record["mill_id"],
                    "volume_m3": record["volume_m3"],
                    "available": False,
                    "reason": "no mill economics or willingness-to-pay row for this facility",
                }
            )
            continue
        value = rate * record["volume_m3"]
        total += value
        covered += record["volume_m3"]
        detail.append(
            {
                "mill_id": record["mill_id"],
                "volume_m3": record["volume_m3"],
                "available": True,
                "rate_per_m3": rate,
                "basis": basis,
                "value_cad": round(value, 2),
                "source": source,
            }
        )
    if missing and not total:
        return {
            "component": "mill_gate_revenue",
            "available": False,
            "reason": "no mill in the plan has an economics row",
            "detail": detail,
        }
    return {
        "component": "mill_gate_revenue",
        "available": True,
        "value_cad": round(total, 2),
        "volume_covered_m3": round(covered, 3),
        "basis": "delivered volume at the facility's sawlog value per cubic metre",
        "source": "data/supply_chain/facilities/mill_economics.csv or mill_wtp.csv",
        "detail": detail,
        "mills_without_a_value": missing,
    }


def stumpage() -> dict:
    """Return the stumpage component, which the repository cannot yet source."""

    return {
        "component": "stumpage",
        "available": False,
        "reason": "no stumpage source is committed in this repository",
    }


def check(components: list[dict]) -> list[str]:
    """Return the problems a set of components carries.

    Parameters
    ----------
    components : list of dict
        The component records.

    Returns
    -------
    list of str
        One message per component that carries a number without a source, or
        that claims availability without a source.
    """

    problems = []
    for component in components:
        name = component.get("component", "?")
        if component.get("available"):
            if not component.get("source"):
                problems.append(f"{name}: available but carries no source")
            if "value_cad" in component and not component.get("source"):
                problems.append(f"{name}: a value without a source")
        elif not component.get("reason"):
            problems.append(f"{name}: unavailable but gives no reason")
        for entry in component.get("detail", []):
            if entry.get("available") and not entry.get("source"):
                problems.append(f"{name}: a mill entry carries a value without a source")
    return problems


def main() -> int:
    """Build the cash flow for one operational plan."""

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--plan", type=Path, required=True)
    parser.add_argument("--tsa", default=None, help="two-digit TSA code; read from the plan when omitted")
    parser.add_argument("--check", action="store_true", help="fail on a component without a source")
    args = parser.parse_args()

    plan_result = json.loads((args.plan / "result.json").read_text(encoding="utf-8"))
    tsa = args.tsa or str(plan_result.get("tsa", "")).zfill(2)
    records = mill_records(plan_result, tsa)

    components = [
        harvesting_cost(args.plan),
        hauling_cost(records),
        mill_revenue(records),
        stumpage(),
    ]
    delivered = float(plan_result.get("delivered_volume_m3", 0.0))
    revenue = next((c for c in components if c["component"] == "mill_gate_revenue"), {})
    costs = [c for c in components if c["component"] in {"harvesting", "hauling"} and c.get("available")]
    revenue_available = bool(revenue.get("available"))
    covered = min(
        [c.get("volume_covered_m3", delivered) for c in [revenue, *costs] if c.get("available")]
        or [0.0]
    )
    fully_covered = revenue_available and covered >= delivered - 1e-6
    covered_net = (
        revenue["value_cad"] - sum(c["value_cad"] for c in costs) if revenue_available else None
    )
    net = covered_net if fully_covered else None

    payload = {
        "tsa": tsa,
        "plan": str(args.plan),
        "delivered_volume_m3": delivered,
        "components": components,
        "revenue_cad": revenue.get("value_cad") if revenue.get("available") else None,
        "cost_cad": round(sum(c["value_cad"] for c in costs), 2),
        "net_cad": round(net, 2) if net is not None else None,
        "net_reason": (
            None
            if net is not None
            else f"the cash flow covers {covered:,.0f} of {delivered:,.0f} m3, so no net is reported"
        ),
        "covered_net_cad": round(covered_net, 2) if covered_net is not None else None,
        "volume_covered_m3": round(covered, 3),
        "complete": all(c.get("available") for c in components),
    }
    (args.plan / "cash_flow.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    print(f"delivered volume: {delivered:,.0f} m3")
    for component in components:
        if component.get("available"):
            print(f"  {component['component']:20s} {component['value_cad']:>15,.0f} CAD  [{component['source']}]")
        else:
            print(f"  {component['component']:20s} {'unavailable':>15s}  {component['reason']}")
    print(f"  volume covered: {payload['volume_covered_m3']:,.0f} of {delivered:,.0f} m3")
    if payload["net_cad"] is None:
        print(f"  {'net':20s} {'unavailable':>15s}  {payload['net_reason']}")
        if payload["covered_net_cad"] is not None:
            print(f"  {'net (covered)':20s} {payload['covered_net_cad']:>15,.0f} CAD")
    else:
        print(f"  {'net':20s} {payload['net_cad']:>15,.0f} CAD")
    print(f"  complete: {payload['complete']}")

    problems = check(components)
    for problem in problems:
        print(f"  problem: {problem}")
    print(f"wrote {args.plan / 'cash_flow.json'}")
    if args.check and problems:
        print("check failed: a component carries a number without a source")
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
