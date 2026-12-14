#!/usr/bin/env python3
"""Apply TSA 07 existing-managed and minimum-operability rules to a Patchworks XML.

The Golden TSA TSR models existing managed stands on the 500-series yield curves and
uses the Table 59 minimum merchantability ages.  The generic Patchworks exporter uses
the curve CMAI minus 20 years as the cleatcut minimum age, which is far above the TSR
minimum for low-site AUs, and it has no AU transition for the existing-managed AUs.

This script makes those two TSA 07-specific edits explicit and reproducible:

* set each AU's CC ``minage`` to the TSR Table 59 value;
* move an existing-managed stand to its future managed AU after CC.
"""

from __future__ import annotations

import argparse
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

# TSR Table 59 minimum age to reach merchantability, by leading species/type.
MIN_AGE_BY_AU = {
    # ESSF / ICH / MS natural and future managed AUs (100/200 series).
    "701000": 60,  # ESSF_SE
    "702000": 60,
    "703000": 60,
    "701001": 60,  # ESSF_BL
    "702001": 60,
    "703001": 60,
    "701002": 60,  # ICH_FDI
    "702002": 60,
    "703002": 60,
    "701003": 60,  # ICH_SE
    "702003": 60,
    "703003": 60,
    "701004": 60,  # ICH_HW
    "702004": 60,
    "703004": 60,
    "701005": 60,  # MS_SE
    "702005": 60,
    "703005": 60,
    "701006": 50,  # ICH_CW
    "702006": 50,
    "703006": 50,
    "701007": 40,  # ICH_PLI
    "702007": 40,
    "703007": 40,
    "701008": 60,  # ICH_SX
    "702008": 60,
    "703008": 60,
    # Existing managed (500-series) AUs.
    "715001": 60,  # Fd dry
    "715002": 60,  # Fd wet
    "715003": 50,  # Cw
    "715004": 60,  # Hw
    "715005": 60,  # B, S
    "715006": 60,  # S mixed
    "715007": 40,  # Pine
}

# Existing-managed AU -> future managed AU used after the first harvest.
FUTURE_AU = {
    "715001": "703002",
    "715002": "703002",
    "715003": "703006",
    "715004": "703004",
    "715005": "703003",
    "715006": "703008",
    "715007": "703007",
}


def fix_tree(root: ET.Element) -> tuple[int, int]:
    """Apply min-age and AU-transition edits in place; return counts."""
    min_age_changes = 0
    au_transitions = 0
    for select in root.iter("select"):
        statement = select.get("statement", "")
        match = re.search(r"AU eq (\d+)", statement)
        if not match:
            continue
        au = match.group(1)
        for treatment in select.findall(".//treatment"):
            if treatment.get("label") != "CC":
                continue
            target_age = MIN_AGE_BY_AU.get(au)
            if target_age is not None and treatment.get("minage") != str(target_age):
                treatment.set("minage", str(target_age))
                min_age_changes += 1
            if (
                au in FUTURE_AU
                and "ORIGIN eq 'planted'" in statement
                and "treatment eq 'CC'" not in statement
            ):
                transition = treatment.find("transition")
                if transition is None:
                    continue
                if any(assign.get("field") == "AU" for assign in transition.findall("assign")):
                    continue
                ET.SubElement(
                    transition,
                    "assign",
                    {"field": "AU", "value": f"'{FUTURE_AU[au]}'"},
                )
                au_transitions += 1
    return min_age_changes, au_transitions


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    tree = ET.parse(args.input)
    changes, transitions = fix_tree(tree.getroot())
    args.output.parent.mkdir(parents=True, exist_ok=True)
    tree.write(args.output, encoding="UTF-8", xml_declaration=True)
    summary = {
        "input": str(args.input),
        "output": str(args.output),
        "min_age_changes": changes,
        "au_transitions": transitions,
        "min_age_by_au": MIN_AGE_BY_AU,
        "future_au": FUTURE_AU,
        "untouched": "an analysis unit with no Table 59 entry keeps the exporter's minimum age",
    }
    args.output.with_suffix(".summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps({k: summary[k] for k in ("min_age_changes", "au_transitions")}, indent=2))
    print(f"wrote {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
