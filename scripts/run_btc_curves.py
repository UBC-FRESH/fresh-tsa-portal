#!/usr/bin/env python3
"""Generate a lane's managed yield curves with the known-valid BatchTIPSY BTC run.

This is the replacement for the removed TIPSY bridge. It prepares the lane's
raw ``03_input`` table through ``fresh_tipsy.btc``, runs BatchTIPSY with the
validated BTC install, validates the output, and writes the FEMIC-compatible
``04_output`` table for ``femic tsa post-tipsy``.

Usage:
    python scripts/run_btc_curves.py --instance-root full-builds/tsa-48 --tsa 48
"""

from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

import pandas as pd

PORTAL = Path(__file__).resolve().parents[1]
WORKSPACE = PORTAL.parent
for candidate in (WORKSPACE / "fresh-tipsy/src", WORKSPACE / "fresh-tipsy"):
    if (candidate / "fresh_tipsy").is_dir() and str(candidate) not in sys.path:
        sys.path.insert(0, str(candidate))

from femic.pipeline.tipsy import run_btc_cli
from fresh_tipsy.btc import (
    SiteIndexCandidate,
    prepare_btc_input,
    read_btc_input,
    read_btc_output,
    read_vri_species,
    validate_btc_output,
    write_btc_input,
)

AGES: tuple[int, ...] = tuple(range(0, 351, 10))


class _LaneContext:
    """Minimal fresh-tipsy context built from the lane's own input and parameters."""

    def __init__(self, rows, parameters: dict[int, float], template_species: frozenset[str]):
        self._zone = {int(float(row.get("feature_id", 0))): str(row.get("bec_zone", "")) for row in rows}
        self._parameters = parameters
        self._template = template_species
        self._species = {
            int(float(row.get("feature_id", 0))): tuple(
                sorted(
                    {
                        str(row.get(column, "")).strip()
                        for column in ("planted_species1", "planted_species2", "planted_species3", "planted_species4", "planted_species5",
                                       "natural_species1", "natural_species2", "natural_species3", "natural_species4", "natural_species5")
                        if str(row.get(column, "")).strip()
                    }
                )
            )
            for row in rows
        }

    def zone(self, feature_id: int) -> str:
        return self._zone.get(int(feature_id), "")

    def stand_species(self, feature_id: int) -> tuple[str, ...]:
        return self._species.get(int(feature_id), ())

    def priced_species(self, feature_id: int) -> frozenset[str]:
        return self._template

    def site_index_candidates(self, feature_id: int, species: str) -> tuple[SiteIndexCandidate, ...]:
        value = self._parameters.get(int(feature_id))
        if value is None or value <= 0:
            return ()
        return (SiteIndexCandidate(source="TIPSY parameter table", value=float(value), stands=0),)


def _find_install(explicit: Path | None, tipsy_source: Path | None) -> Path:
    candidates: list[Path] = []
    if explicit is not None:
        candidates.append(explicit)
    if tipsy_source is not None:
        candidates.extend([tipsy_source, tipsy_source.parent])
    env_install = os.environ.get("FEMIC_BTC_INSTALL")
    if env_install:
        candidates.append(Path(env_install))
    scratch = WORKSPACE / "fresh-tsa-portal" / "tipsy_io" / "scratch"
    if scratch.is_dir():
        candidates.extend(sorted(scratch.glob("*/btc_install")))
    for candidate in candidates:
        if (candidate / "tipsybtc-wine.sh").is_file() and (candidate / "Database").is_dir():
            return candidate
    raise SystemExit(
        "no BatchTIPSY BTC install found; set FEMIC_BTC_INSTALL to an install "
        "directory containing tipsybtc-wine.sh, TimberSupply.rpt and Database"
    )


def _input_file(root: Path, code: str) -> Path:
    data = root / "data"
    candidates = [
        data / f"03_input-{code}.csv",
        data / f"03_input-tsa{code}.csv",
    ]
    for candidate in candidates:
        if candidate.is_file():
            return candidate
    matches = sorted(data.glob(f"03_input*{code}*.csv"))
    if not matches:
        raise SystemExit(f"no 03_input table for TSA {code} under {data}")
    return matches[0]


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--instance-root", type=Path, required=True)
    parser.add_argument("--tsa", required=True)
    parser.add_argument("--tipsy-source", type=Path, default=None)
    parser.add_argument("--install", type=Path, default=None)
    parser.add_argument("--timeout", type=float, default=180.0)
    args = parser.parse_args(argv)
    code = str(args.tsa).zfill(2)
    root = args.instance_root.resolve()
    data = root / "data"
    raw = _input_file(root, code)
    install = _find_install(args.install, args.tipsy_source)
    fieldnames, rows = read_btc_input(raw)
    params_path = data / f"tipsy_params_tsa{code}.xlsx"
    parameters: dict[int, float] = {}
    if params_path.is_file():
        table = pd.read_excel(params_path, sheet_name=0)
        if {"AU", "SI"} <= set(table.columns):
            parameters = {
                int(row.AU): float(row.SI)
                for row in table.itertuples(index=False)
                if pd.notna(row.AU) and pd.notna(row.SI)
            }
    if not parameters:
        raise SystemExit(f"TSA {code}: no TIPSY parameter table {params_path}")
    species_table = read_vri_species(install / "vriSpecies.txt")
    template = frozenset(str(name)[:-3].upper() for name in fieldnames if str(name).endswith("_si"))
    raw_rows = [{str(name): str(row.get(name, "") or "") for name in fieldnames} for row in rows]
    prepared, report = prepare_btc_input(
        raw_rows,
        fieldnames=fieldnames,
        species_table=species_table,
        context=_LaneContext(raw_rows, parameters, template),
    )
    fixed = data / f"03_input-tsa{code}_btc_fixed.csv"
    write_btc_input(fixed, fieldnames, prepared)
    prepared_path = data / f"03_input-tsa{code}_btc_prepared.csv"
    frame = pd.read_csv(fixed)
    frame.to_csv(prepared_path, index=False)
    output = data / f"04_output-tsa{code}.csv"
    error = data / f"04_error-tsa{code}.csv"
    for path in (output, error):
        if path.exists():
            path.unlink()
    env = dict(os.environ)
    env.setdefault("FEMIC_BTC_WINEPREFIX", str(WORKSPACE / ".opencode/tmp/wineprefix-btc"))
    env.setdefault("FEMIC_BTC_DISPLAY", ":101")
    result = run_btc_cli(
        input_csv=prepared_path,
        mode="TSR",
        output_csv=output,
        error_csv=error,
        executable_path=install / "tipsybtc-wine.sh",
        report_template=install / "TimberSupply.rpt",
        copy_install=True,
        log_dir=data / "tipsy_logs",
        run_id=f"btc_{code}",
        timeout_seconds=args.timeout,
        env=env,
    )
    if result.exit_code != 0 or not output.is_file():
        raise SystemExit(f"TSA {code}: BatchTIPSY failed with exit {result.exit_code}")
    output_rows = read_btc_output(output)
    error_rows = read_btc_output(error) if error.is_file() else []
    validate_btc_output(output_rows, error_rows=error_rows, ages=AGES)
    report_path = data / f"03_input-tsa{code}_btc_fixed.json"
    report_path.write_text(
        json.dumps(
            {
                "tsa": code,
                "method": "BatchTIPSY BTC",
                "input": raw.name,
                "output": output.name,
                "features": len(output_rows),
                **report.as_dict(),
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    print(json.dumps({"tsa": code, "features": len(output_rows), "output": str(output), "remapped": len(report.remapped), "fills": len(report.site_index_fills)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
