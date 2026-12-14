#!/usr/bin/env python3
"""Run the known-good TSA 07 BTC install over every TSA 03_input file.

The legacy TIPSY run used the wrong site index (TSA 02 ICH_CW: input SI 14.6,
output height at 50 = 31.2 m, volume 3,488 m3/ha). BTC on the same input gives
height 13.0 m and 1,038 m3/ha. This batch generates the BTC curves for every
full build so the instances can be rebuilt on the correct path.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import time
from pathlib import Path

import pandas as pd
from femic.pipeline.tipsy import run_btc_cli

ROOT = Path(__file__).resolve().parents[2]
PORTAL = ROOT / "fresh-tsa-portal"
BUILDS = PORTAL / "full-builds"
INSTALL = BUILDS / "tsa-07/tipsy_io/scratch/tsa07_one/btc_install"
REPORT = Path("/tmp/btc_batch_report.json")


def _prepare_input(path: Path) -> Path:
    frame = pd.read_csv(path)
    for column in frame.columns:
        if column.startswith("genetic_worth"):
            frame[column] = pd.to_numeric(frame[column], errors="coerce").fillna(0.0)
    target = path.with_name(path.stem + "_btc.csv")
    frame.to_csv(target, index=False)
    return target


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tsas", nargs="*", default=None)
    parser.add_argument("--timeout", type=float, default=180.0)
    args = parser.parse_args(argv)

    slugs = (
        [f"tsa-{value.zfill(2)}" for value in args.tsas]
        if args.tsas
        else sorted(path.name for path in BUILDS.glob("tsa-*") if path.is_dir())
    )
    results = []
    for slug in slugs:
        data_dir = BUILDS / slug / "data"
        code = slug.split("-")[1]
        candidates = [
            path
            for path in data_dir.glob("03_input-*.csv")
            if "_btc" not in path.stem and (code in path.stem or slug in path.stem)
        ]
        if not candidates:
            results.append({"slug": slug, "status": "missing_input"})
            continue
        input_path = min(candidates, key=lambda path: len(path.name))
        prepared = _prepare_input(input_path)
        output = input_path.with_name(f"04_output-{slug}_btc.csv")
        error = input_path.with_name(f"04_error-{slug}_btc.csv")
        started = time.monotonic()
        try:
            result = run_btc_cli(
                input_csv=prepared,
                mode="TSR",
                output_csv=output,
                error_csv=error,
                executable_path=INSTALL / "tipsybtc-wine.sh",
                report_template=INSTALL / "TimberSupply.rpt",
                copy_install=True,
                log_dir=Path("/tmp/btc_batch_logs"),
                run_id=f"batch_{slug}",
                timeout_seconds=args.timeout,
            )
            status = "ok" if result.exit_code == 0 and output.is_file() else "failed"
            results.append(
                {
                    "slug": slug,
                    "status": status,
                    "exit_code": result.exit_code,
                    "duration_sec": round(time.monotonic() - started, 1),
                    "output": str(output),
                }
            )
        except Exception as exc:  # noqa: BLE001
            # A timed-out BTC process can leave the Wine prefix wedged. Reset it
            # before the next TSA so one bad input does not poison the batch.
            subprocess.run(["wineserver", "-k"], capture_output=True, check=False)
            results.append(
                {
                    "slug": slug,
                    "status": "error",
                    "error": str(exc)[-300:],
                    "duration_sec": round(time.monotonic() - started, 1),
                }
            )
        REPORT.write_text(json.dumps(results, indent=2) + "\n", encoding="utf-8")
        print(json.dumps(results[-1]), flush=True)
    counts: dict[str, int] = {}
    for row in results:
        counts[row["status"]] = counts.get(row["status"], 0) + 1
    print(json.dumps({"counts": counts, "total": len(results)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
