#!/usr/bin/env python3
"""Summarise the harvest-level runs across the TSAs.

Each run writes ``scenarios/harvest_level/tsa-XX/comparison.json``. This script
reads every run, joins it with the parsed-TSR rebuild evidence and with the
operational pilot the instance still carries, and writes one table for the
province with the totals the directive needs.

Nothing here is a gate: a TSA whose scenarios did not solve, or whose instance
does not reproduce its parsed TSR base case, is reported with what the data
says.

Usage:
    python scripts/summarise_harvest_level.py
"""

from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INSTANCES = ROOT.parent / "tsa-instances-consistent"
DEFAULT_RUNS = ROOT / "scenarios" / "harvest_level"
DEFAULT_REBUILD = ROOT / "data" / "tsr" / "rebuild"
LEVELS = ("base_case", "level_50", "level_75")


def read_json(path: Path) -> dict:
    """Return a JSON document."""

    return json.loads(path.read_text(encoding="utf-8"))


def fmt(value: float | None) -> str:
    """Return a number formatted for a table, or ``n/a`` when it is missing."""

    return f"{value:,.0f}" if isinstance(value, (int, float)) else "n/a"


def tsr_status(rebuild: Path, tsa: str) -> dict:
    """Return what the parsed-TSR rebuild says about the instance.

    Parameters
    ----------
    rebuild : Path
        Directory holding one ``tsa-XX.json`` per rebuilt profile.
    tsa : str
        Two-digit TSA code.

    Returns
    -------
    dict
        ``state`` and ``difference_percent``; the state is ``no parsed profile``
        when the rationale could not be assembled.
    """

    path = rebuild / f"tsa-{tsa}.json"
    if not path.is_file():
        return {"state": "no parsed profile", "difference_percent": None}
    payload = read_json(path)
    current = payload.get("instance_base_case", {}).get("scheduled_total_m3")
    difference = payload.get("scheduled_total_difference")
    percent = difference / current * 100 if current and difference is not None else None
    if payload.get("matches"):
        state = "reproduces"
    elif payload.get("rebuilt", {}).get("feasible") is False:
        state = "not feasible"
    else:
        state = "differs"
    return {"state": state, "difference_percent": percent}


def pilot_status(instances: Path, tsa: str) -> dict:
    """Return the operational pilot the instance carries."""

    path = instances / f"tsa-{tsa}" / "fhops" / "summary.json"
    if not path.is_file():
        return {"blocks": None, "target_volume_m3": None}
    payload = read_json(path)
    return {
        "blocks": payload.get("blocks"),
        "target_volume_m3": payload.get("target_volume_m3"),
    }


def scenario_row(scenarios: list[dict], name: str) -> dict:
    """Return one scenario of a run, or an empty row."""

    for row in scenarios:
        if row.get("scenario") == name:
            return row
    return {}


def instance_codes(instances: Path) -> list[str]:
    """Return the TSA codes in the instance bundle."""

    return sorted(
        path.name.split("-", 1)[1] for path in instances.glob("tsa-*") if path.is_dir()
    )


def missing_row(runs: Path, rebuild: Path, instances: Path, tsa: str) -> dict:
    """Return the row of a TSA that has no completed run.

    Parameters
    ----------
    runs : Path
        Directory holding ``tsa-XX/comparison.json``.
    rebuild : Path
        Directory holding the parsed-TSR rebuild results.
    instances : Path
        Root of the consistent instance bundle.
    tsa : str
        Two-digit TSA code.

    Returns
    -------
    dict
        A row whose scenarios are all missing, with the reason the TSA has no
        run.
    """

    profile = instances / f"tsa-{tsa}" / "ws4" / "targets" / "base_case_profile.csv"
    if not profile.is_file():
        status = "no base-case profile in the instance"
    elif (runs / f"tsa-{tsa}").is_dir():
        status = "did not finish inside the run budget"
    else:
        status = "not run"
    instance_path = instances / f"tsa-{tsa}" / "instance.json"
    aac = read_json(instance_path).get("aac_m3") if instance_path.is_file() else None
    return {
        "tsa": tsa,
        "aac_m3_per_year": aac,
        "tsr": tsr_status(rebuild, tsa),
        "pilot": pilot_status(instances, tsa),
        "scenarios": {
            name: {
                "status": "missing",
                "profile_m3_per_year": None,
                "feasible": None,
                "delivered_volume_m3": None,
                "net_cad": None,
            }
            for name in LEVELS
        },
        "cash_flow_complete": False,
        "unavailable": [],
        "complete": False,
        "plan_from_own_schedule": False,
        "run_status": status,
    }


def summarise(runs: Path, rebuild: Path, instances: Path) -> list[dict]:
    """Return one row per TSA that has a run.

    Parameters
    ----------
    runs : Path
        Directory holding ``tsa-XX/comparison.json``.
    rebuild : Path
        Directory holding the parsed-TSR rebuild results.
    instances : Path
        Root of the consistent instance bundle.

    Returns
    -------
    list of dict
        One row per TSA, with its scenarios, its TSR state and its pilot.
    """

    rows: list[dict] = []
    codes = instance_codes(instances) if instances.is_dir() else []
    for tsa in codes or sorted(
        path.parent.name.split("-", 1)[1] for path in runs.glob("tsa-*/comparison.json")
    ):
        path = runs / f"tsa-{tsa}" / "comparison.json"
        if not path.is_file():
            rows.append(missing_row(runs, rebuild, instances, tsa))
            continue
        payload = read_json(path)
        scenarios = payload.get("scenarios", [])
        row: dict = {
            "tsa": tsa,
            "aac_m3_per_year": payload.get("aac_m3_per_year"),
            "tsr": tsr_status(rebuild, tsa),
            "pilot": pilot_status(instances, tsa),
            "scenarios": {},
            "cash_flow_complete": False,
            "unavailable": [],
        }
        cash_path = path.parent / "base_case" / "plan" / "cash_flow.json"
        if cash_path.is_file():
            cash = read_json(cash_path)
            row["cash_flow_complete"] = bool(cash.get("complete"))
            row["unavailable"] = [
                {"component": component.get("component"), "reason": component.get("reason", "")}
                for component in cash.get("components", [])
                if component.get("available") is False
            ]
        for name in LEVELS:
            scenario = scenario_row(scenarios, name)
            row["scenarios"][name] = {
                "status": scenario.get("status", "missing"),
                "profile_m3_per_year": scenario.get("profile_m3_per_year"),
                "feasible": scenario.get("feasible"),
                "delivered_volume_m3": scenario.get("delivered_volume_m3"),
                "net_cad": scenario.get("net_cad"),
            }
        row["complete"] = all(row["scenarios"][name]["status"] == "ok" for name in LEVELS)
        # A plan built from the instance's own schedule replaces the bundled pilot.
        row["plan_from_own_schedule"] = row["scenarios"]["base_case"]["status"] == "ok"
        row["run_status"] = "ok" if row["complete"] else "incomplete"
        rows.append(row)
    return rows


def totals(rows: list[dict]) -> dict:
    """Return the delivered volume and net cash flow at each level.

    Parameters
    ----------
    rows : list of dict
        The rows returned by :func:`summarise`.

    Returns
    -------
    dict
        One entry per level with ``delivered_volume_m3`` and ``net_cad``, summed
        over the TSAs whose three scenarios all solved.
    """

    complete = [row for row in rows if row["complete"]]
    result: dict = {"tsas": len(complete)}
    for name in LEVELS:
        result[name] = {
            "delivered_volume_m3": sum(
                row["scenarios"][name]["delivered_volume_m3"] or 0.0 for row in complete
            ),
            "net_cad": sum(row["scenarios"][name]["net_cad"] or 0.0 for row in complete),
        }
    return result


def render(rows: list[dict], summary: dict) -> str:
    """Return the province-wide table as Markdown."""

    complete = [row for row in rows if row["complete"]]
    incomplete = [row for row in rows if not row["complete"]]
    reproducing = [row for row in rows if row["tsr"]["state"] == "reproduces"]
    from_own = [row for row in rows if row["plan_from_own_schedule"]]
    sourced = [row for row in rows if row["cash_flow_complete"]]
    unavailable = sorted(
        {
            (entry["component"], entry["reason"])
            for row in rows
            for entry in row["unavailable"]
            if entry["component"]
        }
    )

    lines = [
        "# Harvest-level scenarios across the TSAs",
        "",
        "Generated by `python scripts/summarise_harvest_level.py`.",
        "",
        f"- TSAs in the bundle: **{len(rows)}**",
        f"- TSAs with all three scenarios solved: **{len(complete)}**",
        f"- TSAs whose instance reproduces its parsed TSR base case: **{len(reproducing)}**",
        f"- TSAs with a plan built from their own strategic schedule: **{len(from_own)}**",
        f"- TSAs whose cash flow has every component sourced: **{len(sourced)}**",
        "",
        "## Totals over the TSAs whose three scenarios all solved",
        "",
        "Each scenario plans the first year of the first strategic period, so the "
        "volumes and the nets are for that year.",
        "",
        "| Level | Delivered m3 | Net CAD |",
        "|---|---:|---:|",
    ]
    for name in LEVELS:
        lines.append(
            f"| {name} | {fmt(summary[name]['delivered_volume_m3'])} | {fmt(summary[name]['net_cad'])} |"
        )
    lines += [
        "",
        "The nets are the cash-flow builder's own. A component with no source is left out of "
        "them, and the runs report it:",
        "",
    ]
    if unavailable:
        for component, reason in unavailable:
            lines.append(f"- `{component}`: {reason}")
    else:
        lines.append("- none")
    lines += [
        "",
        "## Per TSA",
        "",
        "| TSA | AAC m3/yr | Base delivered m3 | 50% delivered m3 | 75% delivered m3 | "
        "Base net CAD | 50% net CAD | 75% net CAD | TSR base case | Own-schedule plan | Run |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---|---|---|",
    ]
    for row in rows:
        scenarios = row["scenarios"]
        tsr = row["tsr"]
        difference = (
            f" ({tsr['difference_percent']:+.1f}%)" if tsr["difference_percent"] is not None else ""
        )
        lines.append(
            f"| {row['tsa']} | {fmt(row['aac_m3_per_year'])} | "
            f"{fmt(scenarios['base_case']['delivered_volume_m3'])} | "
            f"{fmt(scenarios['level_50']['delivered_volume_m3'])} | "
            f"{fmt(scenarios['level_75']['delivered_volume_m3'])} | "
            f"{fmt(scenarios['base_case']['net_cad'])} | "
            f"{fmt(scenarios['level_50']['net_cad'])} | "
            f"{fmt(scenarios['level_75']['net_cad'])} | "
            f"{tsr['state']}{difference} | "
            f"{'yes' if row['plan_from_own_schedule'] else 'no'} | "
            f"{row['run_status']} |"
        )

    if incomplete:
        lines += ["", "## TSAs without a complete run", ""]
        for row in incomplete:
            if row["run_status"] in {"ok", "incomplete"}:
                statuses = ", ".join(
                    f"{name}: {row['scenarios'][name]['status']}" for name in LEVELS
                )
                lines.append(f"- tsa-{row['tsa']}: {statuses}")
            else:
                lines.append(f"- tsa-{row['tsa']}: {row['run_status']}")
    return "\n".join(lines) + "\n"


def main() -> int:
    """Write the province-wide summary of the harvest-level runs."""

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--runs", type=Path, default=DEFAULT_RUNS)
    parser.add_argument("--rebuild", type=Path, default=DEFAULT_REBUILD)
    parser.add_argument("--instances", type=Path, default=None)
    args = parser.parse_args()

    instances = args.instances or Path(os.environ.get("TSA_INSTANCES_ROOT", DEFAULT_INSTANCES))
    rows = summarise(args.runs, args.rebuild, instances)
    summary = totals(rows)
    (args.runs / "summary.json").write_text(
        json.dumps({"rows": rows, "totals": summary}, indent=2) + "\n", encoding="utf-8"
    )
    (args.runs / "SUMMARY.md").write_text(render(rows, summary), encoding="utf-8")
    print(f"runs: {len(rows)}, complete: {summary['tsas']}")
    for name in LEVELS:
        print(
            f"  {name}: delivered {fmt(summary[name]['delivered_volume_m3'])} m3, "
            f"net {fmt(summary[name]['net_cad'])} CAD"
        )
    print(f"wrote {args.runs / 'SUMMARY.md'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
