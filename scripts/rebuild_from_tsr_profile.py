#!/usr/bin/env python3
"""Build a TSA's schedule from its parsed TSR base-case profile.

The rationale states the base case in steps, for example 802,470 m3 a year for
110 years and then 881,290 m3 a year. This script turns the parsed steps into a
harvest profile on the instance's own horizon, builds the schedule from it, and
compares the result with the base case the instance currently carries.

``--all`` runs every TSA whose parsed profile is assembled and writes one result
per TSA plus a summary; the schedules themselves are built in a temporary
directory and are not committed.

Usage:
    python scripts/rebuild_from_tsr_profile.py --tsa 03
    python scripts/rebuild_from_tsr_profile.py --all
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INSTANCES = ROOT.parent / "tsa-instances-consistent"
DEFAULT_OUT = ROOT / "scenarios" / "tsr_profile"
DEFAULT_RESULTS = ROOT / "data" / "tsr" / "rebuild"


def read_json(path: Path) -> dict:
    """Return a JSON document."""

    return json.loads(path.read_text(encoding="utf-8"))


def fmt(value: float | None) -> str:
    """Return a volume formatted for a report, or ``n/a`` when it is missing."""

    return f"{value:,.0f}" if isinstance(value, (int, float)) else "n/a"


def profile_from_steps(steps: list[dict], horizon: int) -> pd.DataFrame:
    """Return an annual harvest profile from parsed steps.

    Parameters
    ----------
    steps : list of dict
        Steps with ``from_year``, ``to_year`` and ``annual_m3``.
    horizon : int
        Number of years the profile must cover. The last step is extended when
        the parsed profile is shorter.

    Returns
    -------
    pandas.DataFrame
        One row per year with ``offset`` and ``annual_m3``.
    """

    levels: dict[int, float] = {}
    for step in steps:
        for year in range(int(step["from_year"]), int(step["to_year"])):
            levels[year] = float(step["annual_m3"])
    if not levels:
        return pd.DataFrame(columns=["offset", "annual_m3"])
    last = max(levels)
    for year in range(last + 1, horizon):
        levels[year] = levels[last]
    return pd.DataFrame(
        [{"offset": year, "annual_m3": levels[year]} for year in sorted(levels) if year < horizon]
    )


def rebuild_one(tsa: str, instances: Path, out: Path) -> dict | None:
    """Rebuild one TSA's schedule and return the comparison.

    Parameters
    ----------
    tsa : str
        Two-digit TSA code.
    instances : Path
        Root of the consistent instance bundle.
    out : Path
        Directory for the profile, schedule and summary.

    Returns
    -------
    dict or None
        The comparison, or ``None`` when the schedule could not be built.
    """

    parsed = read_json(ROOT / "data" / "tsr" / "base_case" / f"tsa-{tsa}.json")
    instance_root = instances / f"tsa-{tsa}"
    instance = read_json(instance_root / "instance.json")
    dataset = instance_root / str(instance["ws4"]["dataset"])
    run_dir = instance_root / str(instance["ws4"]["run"])
    instance_profile = pd.read_csv(instance_root / "ws4" / "targets" / "base_case_profile.csv")
    horizon = int(instance_profile["offset"].max()) + 1

    out.mkdir(parents=True, exist_ok=True)
    profile_path = out / "profile.csv"
    profile_from_steps(parsed["profile"], horizon).to_csv(profile_path, index=False)

    schedule = out / "schedule.csv"
    summary_path = out / "summary.json"
    result = subprocess.run(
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
        capture_output=True,
        text=True,
        check=False,
    )
    (out / "schedule.log").write_text((result.stdout + result.stderr)[-8000:], encoding="utf-8")
    if result.returncode != 0 or not summary_path.is_file():
        return None

    rebuilt = read_json(summary_path)
    current = read_json(run_dir / "summary.json")
    return {
        "tsa": tsa,
        "parsed_horizon_years": parsed["horizon_years"],
        "schedule_horizon_years": horizon,
        "parsed_profile": parsed["profile"],
        "rebuilt": {
            "scheduled_total_m3": rebuilt.get("scheduled_total_m3"),
            "feasible": rebuilt.get("feasible"),
            "min_period_ratio": rebuilt.get("min_period_ratio"),
            "scheduled_blocks": rebuilt.get("scheduled_blocks"),
        },
        "instance_base_case": {
            "scheduled_total_m3": current.get("scheduled_total_m3"),
            "feasible": current.get("feasible"),
            "min_period_ratio": current.get("min_period_ratio"),
            "scheduled_blocks": current.get("scheduled_blocks"),
        },
        "scheduled_total_difference": (
            (rebuilt.get("scheduled_total_m3") or 0.0) - (current.get("scheduled_total_m3") or 0.0)
        ),
        "matches": (
            rebuilt.get("scheduled_total_m3") is not None
            and current.get("scheduled_total_m3") is not None
            and abs(rebuilt["scheduled_total_m3"] - current["scheduled_total_m3"]) < 1.0
        ),
    }


def report(payload: dict) -> None:
    """Print one comparison."""

    print(f"parsed profile: {payload['parsed_profile']}")
    print(
        f"horizon: parsed {payload['parsed_horizon_years']} years, "
        f"schedule {payload['schedule_horizon_years']} years"
    )
    print(
        f"rebuilt:  scheduled {fmt(payload['rebuilt']['scheduled_total_m3'])} m3, "
        f"feasible {payload['rebuilt']['feasible']}"
    )
    print(
        f"current:  scheduled {fmt(payload['instance_base_case']['scheduled_total_m3'])} m3, "
        f"feasible {payload['instance_base_case']['feasible']}"
    )
    print(f"difference: {fmt(payload['scheduled_total_difference'])} m3")


def main() -> int:
    """Rebuild one TSA, or every TSA with an assembled profile."""

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tsa", default=None)
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--resume", action="store_true", help="reuse the results already written")
    parser.add_argument("--instances", type=Path, default=None)
    parser.add_argument("--out", type=Path, default=None)
    parser.add_argument("--results", type=Path, default=DEFAULT_RESULTS)
    args = parser.parse_args()

    instances = args.instances or Path(os.environ.get("TSA_INSTANCES_ROOT", DEFAULT_INSTANCES))

    if args.all:
        args.results.mkdir(parents=True, exist_ok=True)
        rows: list[dict] = []
        failed: list[str] = []
        for path in sorted((ROOT / "data" / "tsr" / "base_case").glob("tsa-*.json")):
            parsed = read_json(path)
            if not parsed.get("assembled"):
                continue
            tsa = str(parsed["tsa_code"])
            result_path = args.results / f"tsa-{tsa}.json"
            if args.resume and result_path.is_file():
                rows.append(read_json(result_path))
                continue
            with tempfile.TemporaryDirectory(prefix="tsr-rebuild-") as tmp:
                payload = rebuild_one(tsa, instances, Path(tmp))
            if payload is None:
                failed.append(tsa)
                print(f"tsa-{tsa}: the schedule could not be built")
                continue
            result_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
            rows.append(payload)
            print(
                f"tsa-{tsa}: rebuilt {fmt(payload['rebuilt']['scheduled_total_m3'])} m3, "
                f"current {fmt(payload['instance_base_case']['scheduled_total_m3'])} m3, "
                f"feasible {payload['rebuilt']['feasible']}, matches {payload['matches']}"
            )

        # A result for a TSA that is no longer assembled would describe a profile
        # that is not in use, so it is removed.
        keep = {row["tsa"] for row in rows}
        for path in sorted(args.results.glob("tsa-*.json")):
            if path.stem.split("-", 1)[1] not in keep:
                path.unlink()

        matching = [row for row in rows if row["matches"]]
        infeasible = [row for row in rows if not row["rebuilt"]["feasible"]]
        differing = [row for row in rows if not row["matches"]]
        lines = [
            "# Instances rebuilt against their parsed TSR base case",
            "",
            "Generated by `python scripts/rebuild_from_tsr_profile.py --all`.",
            "",
            f"- Profiles rebuilt: **{len(rows)}**",
            f"- Matching the instance's base case: **{len(matching)}**",
            f"- Differing from the instance's base case: **{len(differing)}**",
            f"- Not feasible at the parsed profile: **{len(infeasible)}**",
            f"- Schedules that could not be built: **{len(failed)}**",
            "",
            "| TSA | Rebuilt m3 | Instance m3 | Difference | Feasible | Matches |",
            "|---|---:|---:|---:|---|---|",
        ]
        for row in rows:
            lines.append(
                f"| {row['tsa']} | {fmt(row['rebuilt']['scheduled_total_m3'])} | "
                f"{fmt(row['instance_base_case']['scheduled_total_m3'])} | "
                f"{fmt(row['scheduled_total_difference'])} | {row['rebuilt']['feasible']} | "
                f"{row['matches']} |"
            )
        (args.results / "SUMMARY.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
        print(f"rebuilt {len(rows)} profiles, {len(matching)} match, {len(infeasible)} infeasible")
        print(f"wrote {args.results}")
        return 0

    if not args.tsa:
        print("give --tsa or --all")
        return 1
    out = args.out or (DEFAULT_OUT / f"tsa-{args.tsa}")
    payload = rebuild_one(args.tsa, instances, out)
    if payload is None:
        print(f"the schedule could not be built; see {out / 'schedule.log'}")
        return 1
    (out / "result.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    report(payload)
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
