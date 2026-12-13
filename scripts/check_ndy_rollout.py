#!/usr/bin/env python3
"""Check the stock-NDY rollout records against their run directories.

For every instance with a rollout record this verifies the run directory is
complete, the recorded objective matches the run summary, the NDY window is the
final five periods, and the instance contract points at the targets and run.
Instances whose NDY window is not met are reported, not failed: the ending
inventory constraint is allowed to bind against the published level profile.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
WS4 = ROOT.parent
INSTANCES = WS4 / "tsa-instances-consistent"
STOCK = "feature.Yield.managed.Total"
PERIOD = 10
NDY_WINDOW = 5


def check(code: str) -> dict:
    """Verify one instance's rollout record against its run directory.

    Parameters
    ----------
    code : str
        TSA code.

    Returns
    -------
    dict
        The check result for the instance.
    """
    record_path = ROOT / "runtime" / "industrial" / f"tsa{code}_setup" / "ndy_stock_rollout.json"
    if not record_path.is_file():
        return {"tsa": code, "status": "missing_record"}
    record = json.loads(record_path.read_text())
    root = INSTANCES / f"tsa-{code}"
    run = root / "ws4" / "runs" / "base_case_ndy_stock"
    problems: list[str] = []
    if record.get("status") == "not_evaluable":
        instance = json.loads((root / "instance.json").read_text())
        scenario = (instance.get("ws4") or {}).get("ndy_stock") or {}
        if scenario.get("evaluable") is not False:
            problems.append("instance does not record the scenario as not evaluable")
        if not record.get("yield_gap", {}).get("tracks_without_yield_curve"):
            problems.append("not-evaluable record has no measured yield gap")
        if run.exists():
            problems.append("a run directory exists for a scenario that is not evaluable")
        return {
            "tsa": code,
            "tsa_name": record.get("tsa_name"),
            "status": "ok" if not problems else "problem",
            "problems": problems,
            "objective": None,
            "exact_match": None,
            "ndy_rows": 0,
            "ndy_met": 0,
            "ndy_satisfied": None,
            "final_over_initial": None,
            "valid": True,
            "not_evaluable": True,
            "seed": record.get("seed"),
            "index_source": None,
        }
    for name in ("state-watch.json", "schedule.csv", "account_values.csv", "report_targets.csv"):
        if not (run / name).is_file():
            problems.append(f"missing {name}")
    summary = json.loads((run / "state-watch.json").read_text()) if (run / "state-watch.json").is_file() else {}
    if summary and record.get("objective") is not None:
        if abs(float(summary.get("objective", 0)) - float(record["objective"])) > 1e-6:
            problems.append("record objective does not match run summary")
    if summary.get("exact_match") is not True:
        problems.append("run is not exact-match verified")
    if int(record.get("target_account_nan") or 0):
        problems.append(
            f"{record['target_account_nan']} non-finite target-account values in the run"
        )
    ndy_rows = 0
    ndy_met = 0
    if (run / "report_targets.csv").is_file():
        targets = pd.read_csv(run / "report_targets.csv")
        ndy = targets[
            (targets["account"] == STOCK)
            & (targets["kind"].astype(str).str.contains("ndy"))
        ]
        ndy_rows = len(ndy)
        ndy_met = int((ndy["status"] == "met").sum())
        if ndy_rows and ndy_rows != NDY_WINDOW:
            problems.append(f"expected {NDY_WINDOW} NDY rows, found {ndy_rows}")
    instance = json.loads((root / "instance.json").read_text())
    ws4 = instance.get("ws4", {})
    if ws4.get("ndy_stock_targets") != "ws4/targets/base_case_ndy_stock.yaml":
        problems.append("instance does not point at the NDY targets")
    if ws4.get("ndy_stock_run") != "ws4/runs/base_case_ndy_stock":
        problems.append("instance does not point at the NDY run")
    if (ws4.get("ndy_stock") or {}).get("evaluable") is not True:
        problems.append("instance does not record the scenario as evaluable")
    return {
        "tsa": code,
        "tsa_name": record.get("tsa_name"),
        "status": "ok" if not problems else "problem",
        "problems": problems,
        "objective": record.get("objective"),
        "exact_match": record.get("exact_match"),
        "ndy_rows": ndy_rows,
        "ndy_met": ndy_met,
        "ndy_satisfied": record.get("ndy_satisfied"),
        "final_over_initial": record.get("final_over_initial"),
        "valid": record.get("valid", True),
        "seed": record.get("seed"),
        "index_source": record.get("index_source"),
    }


def main() -> int:
    """Check every recorded rollout and write the report.

    Returns
    -------
    int
        Zero when the check completed.
    """
    codes = sorted(
        path.parent.name.split("_")[0][3:]
        for path in (ROOT / "runtime" / "industrial").glob("tsa*_setup/ndy_stock_rollout.json")
    )
    rows = [check(code) for code in codes]
    payload = {
        "instances": rows,
        "summary": {
            "records": len(rows),
            "ok": sum(1 for row in rows if row["status"] == "ok"),
            "problems": sum(1 for row in rows if row["status"] == "problem"),
            "ndy_satisfied": sum(1 for row in rows if row.get("ndy_satisfied")),
            "ndy_not_satisfied": sum(1 for row in rows if row.get("ndy_satisfied") is False),
        },
    }
    out = ROOT / "runtime" / "industrial" / "ndy_stock_rollout_check.json"
    out.write_text(json.dumps(payload, indent=2) + "\n")
    print(json.dumps(payload["summary"], indent=2))
    for row in rows:
        if row["status"] != "ok" or row.get("ndy_satisfied") is False:
            print(row["tsa"], row["status"], row.get("problems"), "ndy", row.get("ndy_met"), "/", row.get("ndy_rows"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
