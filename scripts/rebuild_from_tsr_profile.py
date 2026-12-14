#!/usr/bin/env python3
"""Build a TSA's schedule from its parsed TSR base-case profile.

The rationale states the base case in steps, for example 802,470 m3 a year for
110 years and then 881,290 m3 a year. This script turns the parsed steps into a
harvest profile on the instance's own horizon, builds the schedule from it, and
compares the result with the base case the instance currently carries.

Usage:
    python scripts/rebuild_from_tsr_profile.py --tsa 03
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
DEFAULT_OUT = ROOT / "scenarios" / "tsr_profile"


def read_json(path: Path) -> dict:
    """Return a JSON document."""

    return json.loads(path.read_text(encoding="utf-8"))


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


def main() -> int:
    """Rebuild one TSA's schedule from its parsed profile."""

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tsa", required=True)
    parser.add_argument("--instances", type=Path, default=None)
    parser.add_argument("--out", type=Path, default=None)
    args = parser.parse_args()

    parsed_path = ROOT / "data" / "tsr" / "base_case" / f"tsa-{args.tsa}.json"
    if not parsed_path.is_file():
        print(f"no parsed profile for TSA {args.tsa}")
        return 1
    parsed = read_json(parsed_path)
    if not parsed.get("assembled"):
        print(f"the parsed profile for TSA {args.tsa} is not assembled: {parsed.get('reason')}")
        return 1

    instances = args.instances or Path(os.environ.get("TSA_INSTANCES_ROOT", DEFAULT_INSTANCES))
    instance_root = instances / f"tsa-{args.tsa}"
    instance = read_json(instance_root / "instance.json")
    dataset = instance_root / str(instance["ws4"]["dataset"])
    run_dir = instance_root / str(instance["ws4"]["run"])
    instance_profile = pd.read_csv(instance_root / "ws4" / "targets" / "base_case_profile.csv")
    horizon = int(instance_profile["offset"].max()) + 1

    profile = profile_from_steps(parsed["profile"], horizon)
    out = args.out or (DEFAULT_OUT / f"tsa-{args.tsa}")
    out.mkdir(parents=True, exist_ok=True)
    profile_path = out / "profile.csv"
    profile.to_csv(profile_path, index=False)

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
    if result.returncode != 0:
        print(f"the schedule could not be built; see {out / 'schedule.log'}")
        return 1

    rebuilt = read_json(summary_path)
    current = read_json(run_dir / "summary.json")
    payload = {
        "tsa": args.tsa,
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
    }
    (out / "result.json").write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    print(f"parsed profile: {parsed['profile']}")
    print(f"horizon: parsed {parsed['horizon_years']} years, schedule {horizon} years")
    print(
        f"rebuilt:  scheduled {payload['rebuilt']['scheduled_total_m3']:,.0f} m3, "
        f"feasible {payload['rebuilt']['feasible']}, min period ratio "
        f"{payload['rebuilt']['min_period_ratio']}"
    )
    print(
        f"current:  scheduled {payload['instance_base_case']['scheduled_total_m3']:,.0f} m3, "
        f"feasible {payload['instance_base_case']['feasible']}, min period ratio "
        f"{payload['instance_base_case']['min_period_ratio']}"
    )
    print(f"difference: {payload['scheduled_total_difference']:,.0f} m3")
    print(f"wrote {out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
