#!/usr/bin/env python3
"""Special-layout extractors for TSR managed-stand regeneration tables.

Two common layouts are not handled by the generic density-pair extractor:

* TSA 03 / Bulkley style: a vertical block per BEC/site, species codes and
  percentages on separate lines, followed by site indices and density.
* TSA 11 / Kamloops style: one row per BEC zone + previous leading species,
  with eight species-percentage columns followed by genetic worth, density,
  regeneration delay, and opening count.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD_ROOT = ROOT / "full-builds"
OUT_DIR = ROOT / "data" / "tsr_managed_regeneration_inputs"

BEC_LABEL = re.compile(r"^([A-Z]{2,5}[A-Za-z0-9]*)\s*[–-]\s*(.+)$")
SPECIES_CODES = {
    "Pl": "Pli", "Pli": "Pli", "Sx": "Sx", "Sxw": "Sx", "Cw": "Cw",
    "Hw": "Hw", "Bl": "Bl", "Ba": "Bl", "Fd": "Fd", "Fdi": "Fdi",
    "Lw": "Lw", "Py": "Py", "Pw": "Pw", "Se": "Se", "Sw": "Sw",
    "Hm": "Hm", "Ss": "Ss",
}
NUMBER = re.compile(r"^-?\d+(?:\.\d+)?$")


def _species_token(token: str) -> str | None:
    return SPECIES_CODES.get(token.strip().rstrip(","))


def extract_tsa03(text: str) -> list[dict[str, object]]:
    raw_lines = [" ".join(line.split()) for line in text.splitlines()]
    lines: list[str] = []
    index = 0
    while index < len(raw_lines):
        line = raw_lines[index]
        if line.endswith(("–", "-")) and index + 1 < len(raw_lines):
            line = f"{line} {raw_lines[index + 1]}"
            index += 1
        lines.append(line)
        index += 1

    start = next(
        (
            index
            for index, line in enumerate(lines)
            if line.lower().startswith("table 28") and "...." not in line
        ),
        None,
    )
    if start is None:
        return []
    end = next(
        (
            index
            for index, line in enumerate(lines[start + 1 :], start + 1)
            if line.lower().startswith("table 29") and "...." not in line
        ),
        len(lines),
    )

    blocks: list[tuple[str, str, list[str]]] = []
    current: tuple[str, str, list[str]] | None = None
    for line in lines[start:end]:
        match = BEC_LABEL.match(line)
        if match:
            if current is not None:
                blocks.append(current)
            current = (match.group(1), match.group(2), [])
        elif current is not None:
            current[2].append(line)
    if current is not None:
        blocks.append(current)

    rows = []
    for bec, site, body in blocks:
        tokens = []
        for line in body:
            tokens.extend(line.split())
        species = []
        numbers = []
        in_species = False
        for token in tokens:
            code = _species_token(token)
            if code is not None:
                in_species = True
                species.append(code)
            elif NUMBER.match(token):
                if in_species:
                    numbers.append(float(token))
        if len(species) < 2 or len(numbers) < 2 * len(species) + 1:
            continue
        n = len(species)
        percentages = numbers[:n]
        si = numbers[n : 2 * n]
        density = numbers[2 * n]
        rows.append(
            {
                "bec": bec,
                "site": site,
                "species_composition": [
                    f"{code}{int(round(percent))}"
                    for code, percent in zip(species, percentages)
                ],
                "site_index": [round(value, 1) for value in si],
                "density": int(round(density)),
            }
        )
    return rows


WIDE_ROW = re.compile(
    r"^(?P<bec>[A-Z]{2,5})\s+(?P<prev>[A-Z])\s+"
    r"(?P<values>(?:-?\d+(?:\.\d+)?\s+){10,}-?\d+(?:\.\d+)?)\s*$"
)


def extract_tsa11(text: str) -> list[dict[str, object]]:
    rows = []
    for line in text.splitlines():
        compact = " ".join(line.split())
        match = WIDE_ROW.match(compact)
        if not match:
            continue
        values = [float(value) for value in match.group("values").split()]
        if len(values) < 13:
            continue
        composition = values[:8]
        rows.append(
            {
                "bec": match.group("bec"),
                "previous_leading_species": match.group("prev"),
                "species_composition_pct": {
                    code: value
                    for code, value in zip(
                        ("B", "C", "CD", "F", "H", "L", "P", "S"), composition
                    )
                    if value > 0
                },
                "genetic_worth_pct": {
                    code: round(value, 1)
                    for code, value in zip(("F", "L", "P", "S"), values[8:12])
                },
                "density": int(round(values[12])),
                "regen_delay": round(values[13], 1) if len(values) > 13 else None,
                "openings": int(values[14]) if len(values) > 14 else None,
            }
        )
    return rows


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out-dir", type=Path, default=OUT_DIR)
    args = parser.parse_args()
    args.out_dir.mkdir(parents=True, exist_ok=True)

    tsa03 = BUILD_ROOT / "tsa-03" / "reference" / "03ts11dp.txt"
    if tsa03.is_file():
        rows = extract_tsa03(tsa03.read_text(encoding="utf-8", errors="ignore"))
        (args.out_dir / "tsa-03.json").write_text(
            json.dumps({"slug": "tsa-03", "layout": "vertical", "rows": rows}, indent=2)
            + "\n",
            encoding="utf-8",
        )
        print(f"tsa-03: {len(rows)} rows")

    tsa11 = BUILD_ROOT / "tsa-11" / "reference" / "11tsdp_14.txt"
    if tsa11.is_file():
        rows = extract_tsa11(tsa11.read_text(encoding="utf-8", errors="ignore"))
        (args.out_dir / "tsa-11.json").write_text(
            json.dumps({"slug": "tsa-11", "layout": "wide", "rows": rows}, indent=2)
            + "\n",
            encoding="utf-8",
        )
        print(f"tsa-11: {len(rows)} rows")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
