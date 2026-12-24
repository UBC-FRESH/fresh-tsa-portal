#!/usr/bin/env python3
"""Solve a published scenario with the resident state-watch annealer.

This is the FreshForge scenario-solve node. It takes a compiled dataset, the
published targets and an explicit seed schedule, then:

1. ensures the compact candidate index matches the dataset (rebuilding it when
   the dataset content changes or the index predates the fingerprint sidecar);
2. runs the resident ``state-watch`` simulated annealer from ``ws4-public-demo``
   starting from the explicit seed schedule, never from an empty schedule and
   never using ``--seed-greedy``;
3. simulates the solved schedule with ``ws4 simulate`` and writes the target
   report with ``ws4 report``;
4. verifies the state-watch exact match and writes ``summary.json`` with the
   solver provenance, target status, simulated totals and period ratios.

The result is a solver outcome (targets met or targets still short after the
iteration/time budget). A short result is not a proof of infeasibility and is
never labelled as one.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
WORKSPACE = ROOT.parent
WS4_PUBLIC_DEMO = WORKSPACE / "ws4-public-demo"

HARVEST = "product.HarvestedVolume.managed.Total.CC"
STOCK = "feature.Yield.managed.Total"
PERIOD_YEARS = 10


def _sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def _dataset_fingerprint(dataset: Path) -> str:
    """Return a content fingerprint of the files the candidate chains depend on."""

    parts = []
    for name in (
        "manifest.json",
        "blocks.parquet",
        "fragments.parquet",
        "tracks.parquet",
        "treatments.parquet",
    ):
        path = dataset / name
        if path.is_file():
            parts.append(f"{name}:{_sha256(path)}")
    return hashlib.sha256("\n".join(parts).encode("utf-8")).hexdigest()


def _ws4_env() -> dict[str, str]:
    """Return an environment that imports ws4 from ws4-public-demo first."""

    env = dict(os.environ)
    existing = env.get("PYTHONPATH", "")
    env["PYTHONPATH"] = (
        str(WS4_PUBLIC_DEMO) + (os.pathsep + existing if existing else "")
    )
    return env


def _run(command: list[str], log: Path, *, cwd: Path = WORKSPACE) -> None:
    """Run a WS4 command, record its output and fail loudly on an error."""

    result = subprocess.run(
        command,
        cwd=cwd,
        env=_ws4_env(),
        capture_output=True,
        text=True,
        check=False,
    )
    output = (result.stdout or "") + (
        "\n" + result.stderr if result.stderr else ""
    )
    log.parent.mkdir(parents=True, exist_ok=True)
    log.write_text(output, encoding="utf-8")
    if result.returncode != 0:
        raise SystemExit(
            f"command failed ({result.returncode}): {' '.join(command)}\n"
            f"{output[-4000:]}"
        )


def ensure_candidate_index(
    dataset: Path,
    targets: Path,
    index_path: Path,
    years: int,
) -> dict[str, object]:
    """Build the compact candidate index when missing or stale."""

    fingerprint = _dataset_fingerprint(dataset)
    sidecar = index_path.with_name(index_path.name + ".fingerprint")
    expected = fingerprint
    if index_path.is_file() and sidecar.is_file():
        if sidecar.read_text(encoding="utf-8").strip() == expected:
            return {
                "path": str(index_path),
                "fingerprint": fingerprint,
                "rebuilt": False,
            }
    index_path.parent.mkdir(parents=True, exist_ok=True)
    code = """
import sys
from pathlib import Path
from ws4.opt.engine import OptimizeConfig, Optimizer
from ws4.opt.model2_index import CandidateIndex

dataset, targets, destination, years = sys.argv[1:5]
optimizer = Optimizer.from_dataset(
    Path(dataset),
    OptimizeConfig(
        years=int(years),
        targets_path=targets,
        iterations=1,
        threads=1,
    ),
)
CandidateIndex.build(optimizer.candidates()).save(destination)
print(f"candidate index: {destination}")
"""
    result = subprocess.run(
        [
            sys.executable,
            "-c",
            code,
            str(dataset),
            str(targets),
            str(index_path),
            str(years),
        ],
        cwd=WORKSPACE,
        env=_ws4_env(),
        capture_output=True,
        text=True,
        check=False,
    )
    log_path = index_path.with_name(index_path.name + ".build.log")
    log_path.write_text(
        (result.stdout or "") + ("\n" + result.stderr if result.stderr else ""),
        encoding="utf-8",
    )
    if result.returncode != 0:
        raise SystemExit(
            "candidate index build failed:\n"
            + ((result.stdout or "") + (result.stderr or ""))[-4000:]
        )
    sidecar.write_text(fingerprint + "\n", encoding="utf-8")
    return {
        "path": str(index_path),
        "fingerprint": fingerprint,
        "rebuilt": True,
    }


def build_summary(
    *,
    run: Path,
    dataset_label: str,
    targets_path: Path,
    targets_label: str,
    seed_label: str,
    candidate_index_label: str,
    candidate_index_info: dict[str, object],
    state_watch: dict[str, object],
    period_years: int,
    requested_iterations: int,
    max_seconds: float | None,
    managed_area_ha: float | None = None,
    years: int = 200,
) -> dict[str, object]:
    """Build the base-case run summary from the solved simulation and report."""

    accounts = pd.read_csv(run / "simulation" / "account_values.csv")
    report_targets = pd.read_csv(run / "report_targets.csv")
    target_doc = yaml.safe_load(targets_path.read_text(encoding="utf-8")) or {}
    target_rows = target_doc.get("targets") or []

    level_targets: dict[int, float] = {}
    width = period_years
    for item in target_rows:
        if str(item.get("account")) != HARVEST:
            continue
        if item.get("flow"):
            continue
        width = int(item.get("period_width", period_years))
        period = int(item["period"])
        minimum = item.get("minimum")
        if minimum is None:
            raise SystemExit(f"harvest level target period {period} has no minimum")
        level_targets[period] = float(minimum)
    if not level_targets:
        raise SystemExit(f"no harvest level targets found in {targets_path}")
    periods = max(level_targets)
    missing = [period for period in range(1, periods + 1) if period not in level_targets]
    if missing:
        raise SystemExit(f"harvest level targets missing periods: {missing}")

    harvest = accounts[accounts["account"] == HARVEST].groupby("offset")["value"].sum()
    stock = accounts[accounts["account"] == STOCK].groupby("offset")["value"].sum()
    per_period = [
        float(
            harvest.reindex(range((period - 1) * width, period * width))
            .fillna(0)
            .sum()
        )
        for period in range(1, periods + 1)
    ]
    target_values = [level_targets[period] for period in range(1, periods + 1)]
    ratios = [
        value / target
        for value, target in zip(per_period, target_values, strict=True)
        if target
    ]
    simulated_total = float(sum(per_period))
    initial_stock = float(stock.get(-1, float("nan")))
    final_stock = float(stock.get(years - 1, float("nan")))
    period_end_stocks = [
        float(stock.get(period * width - 1, float("nan")))
        for period in range(1, periods + 1)
    ]
    finite_stocks = [value for value in period_end_stocks if math.isfinite(value)]
    min_stock = min(finite_stocks) if finite_stocks else float("nan")

    active = report_targets[
        report_targets["status"].astype(str) != "inactive"
    ].copy()
    active["status"] = active["status"].astype(str)
    statuses = active["status"].tolist()
    targets_met = bool(statuses) and all(status == "met" for status in statuses)
    levels = active[active["account"] == HARVEST]
    level_statuses = levels[
        ~levels["kind"].astype(str).str.contains("flow", na=False)
    ]
    levels_below = int((level_statuses["status"] != "met").sum())
    flow_statuses = active[active["kind"].astype(str).str.contains("flow", na=False)]
    flow_below = int((flow_statuses["status"] != "met").sum())
    below = active[active["status"] == "below"]
    above = active[active["status"] == "above"]

    objective = float(state_watch["objective"])
    verified = float(state_watch["verified_objective"])
    exact_match = bool(state_watch.get("exact_match"))
    if not (math.isfinite(objective) and math.isfinite(verified)):
        raise SystemExit("state-watch returned a non-finite objective")
    if not exact_match:
        raise SystemExit(
            "state-watch result did not replay exactly "
            f"(objective {objective} vs verified {verified})"
        )

    solver_status = "targets_met" if targets_met else "targets_short"
    summary: dict[str, object] = {
        "dataset": dataset_label,
        "profile": targets_label,
        "targets": targets_label,
        "period_years": width,
        "periods": periods,
        "profile_total_m3": round(sum(target_values), 3),
        "scheduled_total_m3": round(simulated_total, 3),
        "simulated_total_m3": round(simulated_total, 3),
        "scheduled_blocks": int(
            pd.read_csv(run / "schedule.csv")["block_id"].nunique()
        ),
        "achieved_m3_per_year": [
            round(value / width, 3) for value in per_period
        ],
        "target_m3_per_year": [
            round(value / width, 3) for value in target_values
        ],
        "min_period_ratio": round(min(ratios), 6) if ratios else None,
        "max_period_ratio": round(max(ratios), 6) if ratios else None,
        "feasible": targets_met,
        "simulation_feasible": targets_met,
        "targets_met": targets_met,
        "targets_met_count": int((active["status"] == "met").sum()),
        "targets_total": int(len(active)),
        "levels_below": levels_below,
        "flow_below": flow_below,
        "targets_below": int(len(below)),
        "targets_above": int(len(above)),
        "solver_status": solver_status,
        "engine": "state-watch",
        "metaheuristic": "state-watch",
        "iterations": int(state_watch.get("iterations", 0)),
        "requested_iterations": int(requested_iterations),
        "iteration_budget_exhausted": int(state_watch.get("iterations", 0))
        < int(requested_iterations),
        "objective": objective,
        "verified_objective": verified,
        "exact_match": exact_match,
        "elapsed": state_watch.get("elapsed"),
        "seed_schedule": seed_label,
        "candidate_index": {
            **candidate_index_info,
            "path": candidate_index_label,
        },
        "max_seconds": max_seconds,
        "simulation": "simulation",
        "simulation_periods": len(per_period),
        "min_managed_standing_m3": (
            round(min_stock, 3) if math.isfinite(min_stock) else None
        ),
        "final_managed_standing_m3": (
            round(final_stock, 3) if math.isfinite(final_stock) else None
        ),
        "initial_managed_standing_m3": (
            round(initial_stock, 3) if math.isfinite(initial_stock) else None
        ),
        "mai_m3_per_ha_per_year": (
            round(simulated_total / (managed_area_ha * years), 3)
            if managed_area_ha
            else None
        ),
    }
    return summary


def main(argv: list[str] | None = None) -> int:
    """Run the scenario solve workflow node."""

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dataset", type=Path, required=True)
    parser.add_argument("--targets", type=Path, required=True)
    parser.add_argument("--seed", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument(
        "--candidate-index",
        type=Path,
        required=True,
        help="Compact candidate index path; rebuilt when stale or missing.",
    )
    parser.add_argument("--iterations", type=int, default=1_000_000)
    parser.add_argument("--max-seconds", type=float, default=None)
    parser.add_argument("--years", type=int, default=200)
    parser.add_argument("--period-width", type=int, default=PERIOD_YEARS)
    parser.add_argument("--telemetry", type=Path, default=None)
    parser.add_argument("--managed-area-ha", type=float, default=None)
    parser.add_argument(
        "--overlay-summary",
        type=Path,
        default=None,
        help="the THLB overlay summary; its managed area sets the mean annual increment",
    )
    args = parser.parse_args(argv)

    base = Path.cwd()
    dataset = args.dataset if args.dataset.is_absolute() else (base / args.dataset)
    targets = args.targets if args.targets.is_absolute() else (base / args.targets)
    seed = args.seed if args.seed.is_absolute() else (base / args.seed)
    out = args.out if args.out.is_absolute() else (base / args.out)
    candidate_index = (
        args.candidate_index
        if args.candidate_index.is_absolute()
        else (base / args.candidate_index)
    )
    telemetry = (
        args.telemetry
        if args.telemetry is None or args.telemetry.is_absolute()
        else (base / args.telemetry)
    )
    dataset = dataset.resolve()
    targets = targets.resolve()
    seed = seed.resolve()
    out = out.resolve()
    candidate_index = candidate_index.resolve()
    if telemetry is not None:
        telemetry = telemetry.resolve()

    for label, path in (
        ("dataset", dataset),
        ("targets", targets),
        ("seed", seed),
    ):
        if not path.exists():
            raise SystemExit(f"missing {label}: {path}")
    managed_area = args.managed_area_ha
    if managed_area is None and args.overlay_summary is not None:
        overlay = (
            args.overlay_summary
            if args.overlay_summary.is_absolute()
            else base / args.overlay_summary
        )
        if not overlay.is_file():
            raise SystemExit(f"missing overlay summary: {overlay}")
        overlay_payload = json.loads(overlay.read_text(encoding="utf-8"))
        managed_area = overlay_payload.get("fragments_managed_ha")
    out.mkdir(parents=True, exist_ok=True)
    candidates = ensure_candidate_index(dataset, targets, candidate_index, args.years)

    state_watch_path = out / "state-watch.json"
    schedule_path = out / "schedule.csv"
    seed_state_path = out / "seed-state.npz"
    watch_command = [
        sys.executable,
        "-m",
        "ws4.cli",
        "state-watch",
        "--dataset",
        str(dataset),
        "--targets",
        str(targets),
        "--candidate-index",
        str(candidate_index),
        "--initial-schedule",
        str(seed),
        "--write-seed-state",
        str(seed_state_path),
        "--years",
        str(args.years),
        "--period-width",
        str(args.period_width),
        "--iterations",
        str(args.iterations),
        "--schedule-out",
        str(schedule_path),
        "--summary-out",
        str(state_watch_path),
        "--lns-weight",
        "0.2",
        "--lns-destroy",
        "0.1",
        "--lns-max-destroy",
        "64",
        "--plain",
    ]
    if args.max_seconds is not None:
        watch_command.extend(["--max-seconds", str(args.max_seconds)])
    if telemetry is not None:
        watch_command.extend(["--telemetry", str(telemetry)])
    _run(watch_command, out / "state-watch.log")
    state_watch = json.loads(state_watch_path.read_text(encoding="utf-8"))
    if not state_watch.get("exact_match"):
        raise SystemExit(
            "state-watch result is not an exact replay; see "
            f"{state_watch_path}"
        )

    simulation = out / "simulation"
    if simulation.exists():
        shutil.rmtree(simulation)
    _run(
        [
            sys.executable,
            "-m",
            "ws4.cli",
            "simulate",
            "--dataset",
            str(dataset),
            "--schedule",
            str(schedule_path),
            "--years",
            str(args.years),
            "--out",
            str(simulation),
        ],
        out / "simulate.log",
    )
    _run(
        [
            sys.executable,
            "-m",
            "ws4.cli",
            "report",
            "--run",
            str(simulation),
            "--targets",
            str(targets),
            "--out",
            str(out),
        ],
        out / "report.log",
    )

    summary = build_summary(
        run=out,
        dataset_label=args.dataset.as_posix(),
        targets_path=targets,
        targets_label=args.targets.as_posix(),
        seed_label=args.seed.as_posix(),
        candidate_index_label=args.candidate_index.as_posix(),
        candidate_index_info={
            "fingerprint": candidates["fingerprint"],
            "rebuilt": candidates["rebuilt"],
        },
        state_watch=state_watch,
        period_years=args.period_width,
        requested_iterations=args.iterations,
        max_seconds=args.max_seconds,
        managed_area_ha=managed_area,
        years=args.years,
    )
    (out / "summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    provenance = {
        "schema_version": "fresh.tsa_portal.scenario_solve.v1",
        "dataset": args.dataset.as_posix(),
        "dataset_fingerprint": candidates["fingerprint"],
        "targets": args.targets.as_posix(),
        "targets_sha256": _sha256(targets),
        "seed_schedule": args.seed.as_posix(),
        "seed_schedule_sha256": _sha256(seed),
        "candidate_index": args.candidate_index.as_posix(),
        "candidate_index_rebuilt": candidates["rebuilt"],
        "engine": "ws4.cli state-watch",
        "ws4_public_demo": "ws4-public-demo",
        "years": args.years,
        "period_width": args.period_width,
        "iterations_requested": args.iterations,
        "iterations_completed": state_watch.get("iterations"),
        "max_seconds": args.max_seconds,
        "objective": state_watch.get("objective"),
        "verified_objective": state_watch.get("verified_objective"),
        "exact_match": state_watch.get("exact_match"),
        "elapsed": state_watch.get("elapsed"),
        "targets_met": summary["targets_met"],
        "targets_met_count": summary["targets_met_count"],
        "targets_total": summary["targets_total"],
        "solver_status": summary["solver_status"],
    }
    (out / "scenario_solve.json").write_text(
        json.dumps(provenance, indent=2) + "\n", encoding="utf-8"
    )
    print(
        json.dumps(
            {
                "dataset": args.dataset.as_posix(),
                "engine": "state-watch",
                "iterations": state_watch.get("iterations"),
                "objective": state_watch.get("objective"),
                "exact_match": state_watch.get("exact_match"),
                "targets_met": summary["targets_met"],
                "targets_met_count": summary["targets_met_count"],
                "targets_total": summary["targets_total"],
                "levels_below": summary["levels_below"],
                "flow_below": summary["flow_below"],
                "min_period_ratio": summary["min_period_ratio"],
                "solver_status": summary["solver_status"],
            },
            indent=2,
        )
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
