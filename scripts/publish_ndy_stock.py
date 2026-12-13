#!/usr/bin/env python3
"""Publish the stock-NDY ending-inventory scenario into each instance contract.

Reads the rollout records written by ``rollout_ndy_stock.py`` and stores a
compact scenario block under ``instance.json -> ws4.ndy_stock`` so the portal
can show the formulation, the search result and the closing-window outcome
without re-reading the run directory.

Usage:
    python scripts/publish_ndy_stock.py
    python scripts/publish_ndy_stock.py --codes 23 29
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
WS4 = ROOT.parent
INSTANCES = WS4 / "tsa-instances-consistent"
PERIOD = 10


def _record(code: str) -> dict | None:
    path = ROOT / "runtime" / "industrial" / f"tsa{code}_setup" / "ndy_stock_rollout.json"
    if not path.is_file():
        return None
    try:
        record = json.loads(path.read_text())
    except json.JSONDecodeError:
        return None
    return record if record.get("returncode") == 0 else None


def _scenario(record: dict) -> dict[str, object]:
    if record.get("status") == "not_evaluable":
        return {
            "targets": "ws4/targets/base_case_ndy_stock.yaml",
            "run": None,
            "evaluable": False,
            "reason": record.get("reason"),
            "yield_gap": record.get("yield_gap"),
            "ndy_window_periods": record.get("ndy_window_periods"),
            "horizon_years": record.get("horizon_years"),
        }
    harvest = [float(value) for value in record.get("harvest_per_period_m3") or []]
    window = record.get("ndy_window_periods") or []
    if window and harvest:
        # harvest is indexed by period-1; the window is inclusive of both ends.
        tail = harvest[int(window[0]) - 1 : int(window[1])]
    else:
        tail = []
    level = (sum(tail) / (len(tail) * PERIOD)) if tail else None
    return {
        "targets": "ws4/targets/base_case_ndy_stock.yaml",
        "run": "ws4/runs/base_case_ndy_stock",
        "evaluable": True,
        "engine": record.get("engine"),
        "iterations": record.get("iterations"),
        "objective": record.get("objective"),
        "exact_match": record.get("exact_match"),
        "ndy_window_periods": window,
        "ndy_rows": record.get("ndy_rows"),
        "ndy_met": record.get("ndy_met"),
        "ndy_satisfied": record.get("ndy_satisfied"),
        "ndy_window_changes_m3": record.get("ndy_window_changes_m3"),
        "initial_managed_stock_m3": record.get("initial_managed_stock_m3"),
        "final_managed_stock_m3": record.get("final_managed_stock_m3"),
        "final_over_initial": record.get("final_over_initial"),
        "closing_level_m3_per_year": round(level, 1) if level else None,
        "closing_harvest_per_period_m3": [round(value, 1) for value in tail],
        "horizon_years": record.get("horizon_years"),
        "seed": record.get("seed"),
    }


def main() -> int:
    """Publish the scenario block into every instance contract.

    Returns
    -------
    int
        Zero when every instance was published.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--codes", nargs="*", default=None)
    args = parser.parse_args()

    codes = args.codes or sorted(
        path.parent.name.split("-")[1] for path in INSTANCES.glob("tsa-*/instance.json")
    )
    written = 0
    missing: list[str] = []
    for code in codes:
        code = code.zfill(2)
        record = _record(code)
        if record is None:
            missing.append(code)
            continue
        root = INSTANCES / f"tsa-{code}"
        path = root / "instance.json"
        instance = json.loads(path.read_text())
        ws4 = instance.setdefault("ws4", {})
        scenario = _scenario(record)
        ws4["ndy_stock"] = scenario
        ws4["ndy_stock_targets"] = scenario["targets"]
        if scenario.get("run"):
            ws4["ndy_stock_run"] = scenario["run"]
        else:
            ws4.pop("ndy_stock_run", None)
        path.write_text(json.dumps(instance, indent=2) + "\n")
        written += 1
    print(json.dumps({"published": written, "missing": missing}, indent=2))
    return 0 if not missing else 1


if __name__ == "__main__":
    raise SystemExit(main())
