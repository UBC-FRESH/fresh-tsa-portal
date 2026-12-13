#!/usr/bin/env python3
"""Integrate a BatchTIPSY output into a model-input bundle.

Thin CLI over ``fresh_tipsy.btc``: the rules live in the package. A unit whose
feature is missing from the output, or whose replacement curve is empty,
degenerate, or all zero, is an error - not something to skip.

Usage:
    python scripts/integrate_btc_bundle.py --instance-root full-builds/tsa-30 \
        --btc-output full-builds/tsa-30/data/04_output-tsa-30_btc.csv \
        --bundle data/model_input_bundle --out data/model_input_bundle_btc
"""

from __future__ import annotations

import argparse
from pathlib import Path

from fresh_tipsy.btc import (
    read_au_table,
    read_btc_output,
    read_curve_points,
    replace_treated_curves,
    treated_curve_points,
    write_curve_points,
)

AGES: tuple[int, ...] = tuple(range(0, 351, 10))


def main() -> int:
    """Replace a bundle's treated curves with a BatchTIPSY run."""

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--instance-root", type=Path, required=True)
    parser.add_argument("--btc-output", type=Path, required=True)
    parser.add_argument("--bundle", default="data/model_input_bundle")
    parser.add_argument("--out", default="data/model_input_bundle_btc")
    args = parser.parse_args()

    root = args.instance_root.resolve()
    source = root / args.bundle
    target = root / args.out

    bindings = read_au_table(source / "au_table.csv")
    rows = read_btc_output(args.btc_output)
    points = treated_curve_points(
        rows,
        curve_of_feature={
            binding.feature_id: binding.treated_curve_id for binding in bindings
        },
        ages=AGES,
    )
    merged = replace_treated_curves(
        existing=read_curve_points(source / "curve_points_table.csv"),
        replacement=points,
        bindings=bindings,
    )

    target.mkdir(parents=True, exist_ok=True)
    for name in ("au_table.csv", "curve_table.csv"):
        candidate = source / name
        if candidate.is_file():
            (target / name).write_bytes(candidate.read_bytes())
    write_curve_points(target / "curve_points_table.csv", merged)
    print(f"wrote {target} replaced_AUs={len(bindings)} points={len(merged)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
