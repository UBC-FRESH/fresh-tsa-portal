#!/usr/bin/env python3
"""Roll the stock-NDY ending-inventory scenario out to every portal instance.

For each instance this writes ``ws4/targets/base_case_ndy_stock.yaml`` (NDY on
``feature.Yield.managed.Total`` over the final five periods, no final-stock
floor), runs the default ``ws4 optimize`` state-sa engine into
``ws4/runs/base_case_ndy_stock``, verifies the result and records it under
``runtime/industrial/tsaXX_setup/ndy_stock_rollout.json``. The canonical
published base-case run in ``instance.json`` is left untouched.

Usage:
    python scripts/rollout_ndy_stock.py --codes 01 02 03
    python scripts/rollout_ndy_stock.py --all --jobs 4 --state-max-seconds 600
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
WS4 = ROOT.parent
INSTANCES = WS4 / "tsa-instances-consistent"
PROFILES = ROOT / "data" / "tsr" / "base_case_profiles"
CACHE = WS4 / ".ws4-cache"
STOCK = "feature.Yield.managed.Total"
HARVEST = "product.HarvestedVolume.managed.Total.CC"
PERIOD = 10
NDY_WINDOW = 5

sys.path.insert(0, str(ROOT / "scripts"))
from build_base_case_targets import build_targets  # noqa: E402


def _profile(code: str, instance: dict, root: Path) -> dict:
    path = PROFILES / f"tsa-{code}.json"
    if path.is_file():
        return json.loads(path.read_text())
    # Screening instances have no published profile; use the reconstructed
    # base-case harvest per period, spread evenly across the period years.
    summary_path = root / "ws4" / "summary.reconstructed.json"
    summary = json.loads(summary_path.read_text()) if summary_path.is_file() else {}
    periods = summary.get("harvested_by_offset") or []
    annual: list[float] = []
    for item in sorted(periods, key=lambda entry: int(entry["offset"])):
        annual.extend([float(item["volume_m3"]) / PERIOD] * PERIOD)
    if not annual:
        annual = [float(instance.get("aac_m3") or 0)] * 100
    return {"tsa_name": instance.get("tsa_name"), "annual_m3": annual}


def _run_periods(root: Path, instance: dict) -> int | None:
    """Return the number of periods the published base-case run covers."""
    run = str((instance.get("ws4") or {}).get("run") or "")
    if not run:
        return None
    summary = root / run / "summary.json"
    if not summary.is_file():
        return None
    try:
        periods = json.loads(summary.read_text()).get("periods")
    except json.JSONDecodeError:
        return None
    return int(periods) if periods else None


def _seed(root: Path, instance: dict) -> Path | None:
    """Return the best available starting schedule for the state search.

    The published base-case schedule is preferred because it already realises
    the published level profile; the search then only has to adjust it for the
    stock-NDY window. The constructed seed and the screening reconstruction are
    the fallbacks.
    """
    run = str((instance.get("ws4") or {}).get("run") or "")
    candidates = []
    if run:
        candidates.append(root / run / "schedule.csv")
    candidates += [
        root / "ws4/schedules/base_case_seed.csv",
        root / "ws4/schedules/reconstructed_greedy.csv",
    ]
    for path in candidates:
        if path.is_file():
            return path
    return None


def _yield_gap(dataset: Path) -> dict:
    """Report tracks whose managed-yield curve carries no finite values.

    A block on such a track contributes a non-finite value to
    ``feature.Yield.managed.Total`` in every run, so a stock-NDY target cannot be
    evaluated for the instance at all.
    """
    import numpy as np

    from ws4.sim.engine import Simulator

    simulator = Simulator.from_dataset(dataset)
    table = simulator._curve_table.table
    row_of = simulator._curve_table.row_of
    features = pd.read_parquet(dataset / "features.parquet")
    stock = features[features["label"] == STOCK]
    bad_tracks: list[int] = []
    for row in stock.itertuples(index=False):
        index = row_of.get(int(row.curve_id))
        if index is None:
            continue
        if not np.isfinite(table[index]).all():
            bad_tracks.append(int(row.track_id))
    fragments = simulator.fragments
    on_bad = fragments[fragments["track_id"].isin(bad_tracks)]
    return {
        "tracks_without_yield_curve": len(bad_tracks),
        "blocks_on_those_tracks": int(on_bad["block_id"].nunique()),
        "area_on_those_tracks_ha": round(float(on_bad["area_ha"].sum()), 2),
        "total_blocks": int(fragments["block_id"].nunique()),
        "total_area_ha": round(float(fragments["area_ha"].sum()), 2),
    }


def _verify(out: Path, periods: int) -> dict:
    summary = json.loads((out / "state-watch.json").read_text())
    accounts = pd.read_csv(out / "account_values.csv")
    stock = accounts[accounts["account"] == STOCK].groupby("offset")["value"].sum().sort_index()
    initial = float(stock.get(-1, stock.iloc[0]))
    levels = {p: float(stock.get(p * PERIOD - 1, float("nan"))) for p in range(1, periods + 1)}
    window = range(periods - NDY_WINDOW + 1, periods + 1)
    changes = [levels[p] - levels[p - 1] for p in window]
    targets = pd.read_csv(out / "report_targets.csv")
    ndy = targets[
        (targets["account"] == STOCK) & (targets["kind"].astype(str).str.contains("ndy"))
    ]
    target_accounts = accounts[accounts["account"].isin({STOCK, HARVEST})]
    harvest = accounts[accounts["account"] == HARVEST].groupby("offset")["value"].sum()
    per_period = [
        float(harvest.reindex(range((p - 1) * PERIOD, p * PERIOD)).fillna(0).sum())
        for p in range(1, periods + 1)
    ]
    return {
        "target_account_nan": int(target_accounts["value"].isna().sum()),
        "engine": summary.get("engine"),
        "iterations": summary.get("iterations"),
        "elapsed_s": summary.get("elapsed"),
        "objective": summary.get("objective"),
        "verified_objective": summary.get("verified_objective"),
        "exact_match": summary.get("exact_match"),
        "ndy_rows": int(len(ndy)),
        "ndy_met": int((ndy["status"] == "met").sum()) if len(ndy) else 0,
        "ndy_window_periods": [min(window), max(window)],
        "ndy_window_changes_m3": [round(value, 1) for value in changes],
        "ndy_satisfied": all(value >= -1.0 for value in changes),
        "initial_managed_stock_m3": round(initial, 1),
        "final_managed_stock_m3": round(levels[periods], 1),
        "final_over_initial": round(levels[periods] / initial, 4) if initial else None,
        "harvest_per_period_m3": [round(value, 1) for value in per_period],
    }


def run_one(code: str, iterations: int, state_max_seconds: float) -> dict:
    """Write the targets, run the search, and verify one instance.

    Parameters
    ----------
    code : str
        TSA code.
    iterations : int
        Iteration cap for the state search.
    state_max_seconds : float
        Wall-clock cap for the state search.

    Returns
    -------
    dict
        The rollout record for the instance.
    """
    root = INSTANCES / f"tsa-{code}"
    instance = json.loads((root / "instance.json").read_text())
    profile = _profile(code, instance, root)
    periods = len(profile["annual_m3"]) // PERIOD
    # The scenario is a variant of the published base case, so it runs over the
    # same horizon. A longer published profile is truncated to the run's periods.
    run_periods = _run_periods(root, instance)
    if run_periods and run_periods < periods:
        profile = {**profile, "annual_m3": profile["annual_m3"][: run_periods * PERIOD]}
        periods = run_periods
    targets = build_targets(code, profile, NDY_WINDOW, keep_floor=False)
    target_path = root / "ws4" / "targets" / "base_case_ndy_stock.yaml"
    target_path.parent.mkdir(parents=True, exist_ok=True)
    target_path.write_text(yaml.safe_dump({"targets": targets}, sort_keys=False))

    dataset = root / str(instance["ws4"]["dataset"])
    seed = _seed(root, instance)
    candidate = CACHE / f"tsa-{code}" / "candidates.npz"
    out = root / "ws4" / "runs" / "base_case_ndy_stock"
    if out.exists():
        subprocess.run(["rm", "-rf", str(out)], check=True)

    gap = _yield_gap(dataset)
    if gap["tracks_without_yield_curve"]:
        record = {
            "tsa": code,
            "tsa_name": instance.get("tsa_name"),
            "dataset": str(instance["ws4"]["dataset"]),
            "targets": str(target_path.relative_to(WS4)),
            "run": None,
            "periods": periods,
            "horizon_years": periods * PERIOD,
            "ndy_window_periods": [periods - NDY_WINDOW + 1, periods],
            "seed": str(seed.relative_to(WS4)) if seed is not None else None,
            "returncode": 0,
            "status": "not_evaluable",
            "valid": True,
            "reason": (
                "the dataset has tracks whose managed-yield curve carries no values, so "
                "feature.Yield.managed.Total is non-finite in every run and the stock-NDY "
                "target cannot be evaluated"
            ),
            "yield_gap": gap,
        }
        record_path = (
            ROOT / "runtime" / "industrial" / f"tsa{code}_setup" / "ndy_stock_rollout.json"
        )
        record_path.parent.mkdir(parents=True, exist_ok=True)
        record_path.write_text(json.dumps(record, indent=2) + "\n")
        return record
    cmd = [
        "ws4",
        "optimize",
        "--dataset",
        str(dataset),
        "--targets",
        str(target_path),
        "--years",
        str(periods * PERIOD),
        "--iterations",
        str(iterations),
        "--state-max-seconds",
        str(state_max_seconds),
        "--out",
        str(out),
    ]
    if seed is not None:
        cmd += ["--initial-schedule", str(seed)]
    if candidate.is_file():
        cmd += ["--candidate-index", str(candidate)]
    result = subprocess.run(cmd, capture_output=True, text=True)
    record = {
        "tsa": code,
        "tsa_name": instance.get("tsa_name"),
        "dataset": str(instance["ws4"]["dataset"]),
        "targets": str(target_path.relative_to(WS4)),
        "run": str((out).relative_to(WS4)),
        "periods": periods,
        "horizon_years": periods * PERIOD,
        "ndy_window_periods": [periods - NDY_WINDOW + 1, periods],
        "seed": str(seed.relative_to(WS4)) if seed is not None else None,
        "returncode": result.returncode,
    }
    if result.returncode != 0:
        record["error"] = (result.stdout + result.stderr)[-2000:]
    else:
        record.update(_verify(out, periods))
        state_watch = json.loads((out / "state-watch.json").read_text())
        for key in ("index_source", "seed_blocks", "seed_exact", "seed_projected", "seed_dropped"):
            if key in state_watch:
                record[key] = state_watch[key]
        # A run whose exact re-evaluation disagrees, or whose target accounts carry
        # non-finite values, is not a usable scenario result.
        record["valid"] = bool(record.get("exact_match")) and record.get("target_account_nan") == 0
        instance.setdefault("ws4", {})["ndy_stock_targets"] = str(
            target_path.relative_to(root)
        )
        instance["ws4"]["ndy_stock_run"] = str(out.relative_to(root))
        (root / "instance.json").write_text(json.dumps(instance, indent=2) + "\n")
    record_path = ROOT / "runtime" / "industrial" / f"tsa{code}_setup" / "ndy_stock_rollout.json"
    record_path.parent.mkdir(parents=True, exist_ok=True)
    record_path.write_text(json.dumps(record, indent=2) + "\n")
    return record


def main() -> int:
    """Run the rollout for the requested instances.

    Returns
    -------
    int
        Zero when every instance succeeded.
    """
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--codes", nargs="*", default=None)
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--skip", nargs="*", default=["23", "29"])
    parser.add_argument("--jobs", type=int, default=4)
    parser.add_argument("--iterations", type=int, default=1_000_000)
    parser.add_argument("--state-max-seconds", type=float, default=600.0)
    parser.add_argument("--force", action="store_true", help="re-run instances that already succeeded")
    args = parser.parse_args()

    codes = args.codes or sorted(
        path.parent.name.split("-")[1] for path in INSTANCES.glob("tsa-*/instance.json")
    )
    if args.all:
        codes = sorted(
            path.parent.name.split("-")[1] for path in INSTANCES.glob("tsa-*/instance.json")
        )
    skip = {code.zfill(2) for code in args.skip}
    codes = [code.zfill(2) for code in codes if code.zfill(2) not in skip]
    if not args.force:
        pending = []
        for code in codes:
            record_path = ROOT / "runtime" / "industrial" / f"tsa{code}_setup" / "ndy_stock_rollout.json"
            if record_path.is_file():
                try:
                    record = json.loads(record_path.read_text())
                    if record.get("returncode") == 0 and record.get("valid", True):
                        continue
                except json.JSONDecodeError:
                    pass
            pending.append(code)
        codes = pending
    print(f"rolling out {len(codes)} instances: {codes}", flush=True)

    results: list[dict] = []
    with ThreadPoolExecutor(max_workers=max(1, args.jobs)) as pool:
        futures = {
            code: pool.submit(run_one, code, args.iterations, args.state_max_seconds)
            for code in codes
        }
        for future in as_completed(futures.values()):
            record = future.result()
            results.append(record)
            print(
                json.dumps(
                    {
                        "tsa": record["tsa"],
                        "rc": record["returncode"],
                        "objective": record.get("objective"),
                        "exact": record.get("exact_match"),
                        "ndy": f"{record.get('ndy_met')}/{record.get('ndy_rows')}",
                        "ndy_ok": record.get("ndy_satisfied"),
                        "valid": record.get("valid"),
                        "status": record.get("status", "ok"),
                        "final_over_initial": record.get("final_over_initial"),
                        "error": bool(record.get("error")),
                    }
                ),
                flush=True,
            )
    out = ROOT / "runtime" / "industrial" / "ndy_stock_rollout_summary.json"
    existing = []
    if out.is_file():
        try:
            existing = json.loads(out.read_text()).get("instances", [])
        except json.JSONDecodeError:
            existing = []
    merged = {record["tsa"]: record for record in existing}
    merged.update({record["tsa"]: record for record in results})
    out.write_text(json.dumps({"instances": [merged[key] for key in sorted(merged)]}, indent=2) + "\n")
    print(f"wrote {out}")
    return 0 if all(record["returncode"] == 0 for record in results) else 1


if __name__ == "__main__":
    raise SystemExit(main())
