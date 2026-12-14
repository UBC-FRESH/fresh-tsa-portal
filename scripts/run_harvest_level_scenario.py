#!/usr/bin/env python3
"""Run a TSA at harvest levels of its AAC and compare the scenarios.

The instance's own base case is the reference. Each level writes a harvest
profile of ``level x AAC`` on the instance's own horizon, builds the schedule
from it, plans the first period operationally, and computes the cash flows the
plan induces. The three scenarios are reported side by side with their inputs.

Usage:
    python scripts/run_harvest_level_scenario.py --tsa 01 --levels 0.5 0.75
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INSTANCES = ROOT.parent / "tsa-instances-consistent"
DEFAULT_OUT = ROOT / "scenarios" / "harvest_level"


def read_json(path: Path) -> dict:
    """Return a JSON document."""

    return json.loads(path.read_text(encoding="utf-8"))


def level_profile(base: pd.DataFrame, aac: float, level: float) -> pd.DataFrame:
    """Return the harvest profile for a level of the AAC.

    Parameters
    ----------
    base : pandas.DataFrame
        The instance's own profile, with ``offset`` and ``annual_m3``.
    aac : float
        The instance's allowable annual cut.
    level : float
        The share of the AAC to harvest.

    Returns
    -------
    pandas.DataFrame
        The same horizon with ``annual_m3`` set to the level times the AAC.
    """

    profile = base.copy()
    profile["annual_m3"] = round(level * aac, 3)
    return profile


def run(command: list[str], log: Path) -> bool:
    """Run a command and record its output."""

    result = subprocess.run(command, capture_output=True, text=True, check=False)
    log.write_text((result.stdout + result.stderr)[-8000:], encoding="utf-8")
    return result.returncode == 0


def plan_command(
    tsa: str, offset: int, schedule: Path, out: Path, instances: Path, iters: int = 1000
) -> list[str]:
    """Return the command that plans one scenario.

    The instance root is passed on, so a run against another bundle plans the
    schedule it was given against that bundle's dataset and geometry instead of
    the default one.
    """

    return [
        sys.executable,
        str(ROOT / "scripts" / "build_fhops_scenario.py"),
        "--tsa",
        tsa,
        "--offset",
        str(offset),
        "--schedule",
        str(schedule),
        "--out",
        str(out),
        "--iters",
        str(iters),
        "--instances",
        str(instances),
    ]


def main() -> int:
    """Run the base case and each level, then write the comparison."""

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tsa", default="01")
    parser.add_argument("--levels", type=float, nargs="+", default=[0.5, 0.75])
    parser.add_argument("--offset", type=int, default=0)
    parser.add_argument("--instances", type=Path, default=None)
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args()

    instances = args.instances or Path(os.environ.get("TSA_INSTANCES_ROOT", DEFAULT_INSTANCES))
    instance_root = instances / f"tsa-{args.tsa}"
    instance = read_json(instance_root / "instance.json")
    dataset = instance_root / str(instance["ws4"]["dataset"])
    aac = float(instance["aac_m3"])
    base_profile = pd.read_csv(instance_root / "ws4" / "targets" / "base_case_profile.csv")

    out = args.out or (DEFAULT_OUT / f"tsa-{args.tsa}")
    out.mkdir(parents=True, exist_ok=True)

    scenarios: list[dict] = []
    plan = [("base_case", None)]
    plan += [(f"level_{int(level * 100)}", level) for level in args.levels]

    for name, level in plan:
        directory = out / name
        directory.mkdir(parents=True, exist_ok=True)
        profile_path = directory / "profile.csv"
        if level is None:
            base_profile.to_csv(profile_path, index=False)
        else:
            level_profile(base_profile, aac, level).to_csv(profile_path, index=False)

        schedule = directory / "schedule.csv"
        summary_path = directory / "summary.json"
        ok = run(
            [
                sys.executable,
                str(ROOT / "scripts" / "build_profile_schedule.py"),
                "--dataset",
                str(dataset),
                "--profile",
                str(profile_path),
                "--out",
                str(schedule),
                "--summary",
                str(summary_path),
                "--period-years",
                "10",
            ],
            directory / "schedule.log",
        )
        if not ok:
            print(f"{name}: the schedule could not be built; see {directory / 'schedule.log'}")
            scenarios.append({"scenario": name, "level": level, "status": "schedule_failed"})
            continue

        plan_dir = directory / "plan"
        ok = run(
            plan_command(args.tsa, args.offset, schedule, plan_dir, instances),
            directory / "plan.log",
        )
        if not ok:
            print(f"{name}: the operational plan did not solve; see {directory / 'plan.log'}")
            scenarios.append({"scenario": name, "level": level, "status": "plan_failed"})
            continue

        run(
            [sys.executable, str(ROOT / "scripts" / "build_cash_flows.py"), "--plan", str(plan_dir)],
            directory / "cash_flow.log",
        )

        summary = read_json(summary_path)
        result = read_json(plan_dir / "result.json")
        cash = read_json(plan_dir / "cash_flow.json")
        components = {c["component"]: c for c in cash.get("components", [])}
        scenarios.append(
            {
                "scenario": name,
                "level": level,
                "status": "ok",
                "aac_m3_per_year": aac,
                "profile_m3_per_year": float(base_profile["annual_m3"].iloc[0])
                if level is None
                else round(level * aac, 3),
                "scheduled_total_m3": summary.get("scheduled_total_m3"),
                "feasible": summary.get("feasible"),
                "min_period_ratio": summary.get("min_period_ratio"),
                "blocks_scheduled": summary.get("scheduled_blocks"),
                "period_volume_m3": result.get("strategic_period_volume_m3"),
                "delivered_volume_m3": result.get("delivered_volume_m3"),
                "harvesting_cad": components.get("harvesting", {}).get("value_cad"),
                "hauling_cad": components.get("hauling", {}).get("value_cad"),
                "mill_gate_revenue_cad": components.get("mill_gate_revenue", {}).get("value_cad"),
                "net_cad": cash.get("net_cad"),
                "covered_net_cad": cash.get("covered_net_cad"),
                "volume_covered_m3": cash.get("volume_covered_m3"),
            }
        )

    payload = {"tsa": args.tsa, "aac_m3_per_year": aac, "scenarios": scenarios}
    (out / "comparison.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    lines = [
        f"# Harvest-level scenarios for TSA {args.tsa}",
        "",
        f"AAC: {aac:,.0f} m3/yr. Generated by `python scripts/run_harvest_level_scenario.py`.",
        "",
        "| Scenario | Profile m3/yr | Scheduled m3 | Feasible | Delivered m3 | Harvesting CAD | Hauling CAD | Revenue CAD | Net CAD |",
        "|---|---:|---:|---|---:|---:|---:|---:|---:|",
    ]
    for row in scenarios:
        if row.get("status") != "ok":
            lines.append(f"| {row['scenario']} | {row['status']} | | | | | | | |")
            continue
        lines.append(
            f"| {row['scenario']} | {row['profile_m3_per_year']:,.0f} | "
            f"{row['scheduled_total_m3']:,.0f} | {row['feasible']} | "
            f"{row['delivered_volume_m3']:,.0f} | {row['harvesting_cad']:,.0f} | "
            f"{row['hauling_cad']:,.0f} | {row['mill_gate_revenue_cad']:,.0f} | "
            f"{row['net_cad'] if row['net_cad'] is not None else 'unavailable'} |"
        )
    (out / "COMPARISON.md").write_text("\n".join(lines) + "\n", encoding="utf-8")

    for row in scenarios:
        print(f"{row['scenario']}: {row.get('status')}")
        if row.get("status") == "ok":
            print(
                f"   profile {row['profile_m3_per_year']:,.0f} m3/yr, scheduled "
                f"{row['scheduled_total_m3']:,.0f} m3, delivered {row['delivered_volume_m3']:,.0f} m3"
            )
    print(f"wrote {out}")
    return 0 if all(row.get("status") == "ok" for row in scenarios) else 1


if __name__ == "__main__":
    sys.exit(main())
