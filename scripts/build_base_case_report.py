#!/usr/bin/env python3
"""Build the base-case rollout report from the state-watch verification table."""

from __future__ import annotations

from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
VERIFY = ROOT / "data" / "tsr" / "base_case_verification.csv"
OUT = ROOT / "docs" / "BASE_CASES.md"


def main() -> None:
    frame = pd.read_csv(VERIFY).sort_values("tsa_code")
    lines = [
        "# TSA base-case rollout",
        "",
        "> **Provenance block.** This report is not a validation of the TSR",
        "> base cases. See `docs/INSTANCE_PROVENANCE.md`: 0 instances have a",
        "> documented yield-curve source, 19 use land-base polygons as stands,",
        "> and 3 use synthetic grids. The runs below are unvalidated diagnostics.",
        "",
        "200-year horizon, 20 ten-year accounting periods.",
        "",
        "Level targets are minimum-only aspirations. Flat profiles and stable profile",
        "segments add a dominant ±5% even-flow band. The stock column is a separate 90% diagnostic, not a",
        "base-case constraint. All runs are `base_case_state_seeded`: single-core state-watch refinements",
        "started from the constructed oldest-first seed, not empty-start optimizations.",
        "`objective` is the verified weighted penalty and `exact` means it replays exactly.",
        "",
        "| TSA | Name | Run | Engine | Iterations | Objective | Exact | Levels below | Flow OK | Stock floor | Final stock/initial |",
        "|---|---|---|---:|---:|---|---:|---|---|---:|",
    ]
    for row in frame.itertuples(index=False):
        flow_label = "—" if pd.isna(row.flow_ok) else str(row.flow_ok)
        lines.append(
            f"| {row.tsa_code} | {row.tsa_name} | base_case_state_seeded | {row.engine or '—'} | "
            f"{int(row.iterations) if pd.notna(row.iterations) else 0:,} | "
            f"{row.objective:.3f} | {row.exact_match} | {int(row.levels_below)} | "
            f"{flow_label} | {row.stock_ok} | {row.final_stock_ratio:.4f} |"
        )
    audit = ROOT / "data" / "tsr" / "independence_audit.csv"
    if audit.exists():
        frame = pd.read_csv(audit)
        lines.extend([
            "",
            "## Empty-start independence audit",
            "",
            "The seeded run is the portal default. This sample measures how much the",
            "result depends on the constructed seed by rerunning from an empty schedule.",
            "TSA 10 uses the level-only target set for this audit because its even-flow bands",
            "need a nonzero reference balance; the seeded base case uses the full target set.",
            "",
            "| TSA | Seeded objective | Empty-start objective | Empty-start iterations | Exact | Empty-start targets |",
            "|---|---:|---:|---:|---|---|",
        ])
        for row in frame.itertuples(index=False):
            lines.append(
                f"| {row.tsa_code} | {row.seed_run_objective:.3f} | "
                f"{row.empty_start_objective:.3f} | {int(row.empty_start_iterations):,} | "
                f"{row.empty_start_exact} | {row.empty_start_targets} |"
            )
    OUT.write_text("\n".join(lines) + "\n")
    print("\n".join(lines))
    print(f"wrote {OUT}")


if __name__ == "__main__":
    main()
