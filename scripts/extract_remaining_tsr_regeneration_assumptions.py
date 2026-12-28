#!/usr/bin/env python3
"""Extract the published TSR regeneration assumptions for the remaining eight TSAs.

TSA 10, 14, 15, 20, 27, 31, 38 and 43 were still compiled from the generic
single-species lane template.  This script records the published inputs in
``data/tsr_regeneration_assumptions``:

* TSA 10: updated March 2010 Data Package Table 23 (the 2009 draft Table 19 is
  superseded) and the CWH old-growth site-index adjustment (+10 m, p. 32-33).
* TSA 14: June 2018 Data Package Tables 21/22 and Tables 4/5 method weights.
* TSA 15: January 2021 Data Package sections 5.3.3, 5.15.1, 5.15.2 and 6.3.1;
  no per-AU regeneration table is published, so the documented defaults are
  recorded (provincial site-productivity SI, leading VRI species, standard
  OAFs, Table 42 genetic worth).
* TSA 20: July 2013 Data Package Table 16 and p. 24 notes; 2015 rationale p. 21.
* TSA 27: November 2009 Data Package Table 32 and Table 38 genetic worth.
* TSA 31: September 2008 Data Package Table 17; 2011 rationale p. 17 (SIA).
* TSA 38: September 2015 Data Package Table 27 (future managed stands) and
  Table 28 future effective genetic worth.
* TSA 43: June 2001 analysis report Table A-9 (managed rows 201/203/205/207)
  and p. 115 (2% pine genetic worth); the 2002 AAC/landbase remains in effect
  per the 2013 postponement order and docs/TSR_NASS.md.

``--siteprod`` samples the provincial site-productivity raster at official
model-universe stand centroids, area-weighted per analysis unit and species
band, for the TSAs whose published base case requires the provincial layer.
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import pdfplumber
import rasterio

ROOT = Path(__file__).resolve().parents[1]
WORKSPACE = ROOT.parent
OUT = ROOT / "data" / "tsr_regeneration_assumptions"
BUILDS = ROOT / "full-builds"


def _write(name: str, payload: dict) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / name).write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"wrote data/tsr_regeneration_assumptions/{name}")


def parse_tsa10() -> dict:
    rows = [
        {
            "unit": "A1-A3", "group": "cottonwood", "site_class": "all",
            "method": "natural", "composition": [{"species": "Ac", "percent": 100}],
            "density": 800, "regen_delay": 1, "oaf1_pct": 15, "oaf2_pct": 5,
            "use_untreated": True,
        },
        {
            "unit": "B1", "group": "balsam", "site_class": "good",
            "method": "planted", "composition": [{"species": "Ba", "percent": 100}],
            "density": 4500, "regen_delay": 1, "oaf1_pct": 15, "oaf2_pct": 5,
        },
        {
            "unit": "B2", "group": "balsam", "site_class": "medium",
            "method": "natural", "composition": [{"species": "Ba", "percent": 100}],
            "density": 4500, "regen_delay": 2, "oaf1_pct": 15, "oaf2_pct": 5,
        },
        {
            "unit": "B3", "group": "balsam", "site_class": "poor",
            "method": "natural", "composition": [{"species": "Ba", "percent": 100}],
            "density": 4500, "regen_delay": 2, "oaf1_pct": 15, "oaf2_pct": 5,
        },
        {
            "unit": "B4", "group": "balsam", "site_class": "low",
            "method": "natural", "composition": [{"species": "Ba", "percent": 100}],
            "density": 4500, "regen_delay": 2, "oaf1_pct": 15, "oaf2_pct": 5,
            "use_untreated": True,
        },
        {
            "unit": "C1", "group": "cedar", "site_class": "good",
            "method": "planted", "composition": [{"species": "Cw", "percent": 100}],
            "density": 2000, "regen_delay": 1, "oaf1_pct": 15, "oaf2_pct": 5,
        },
        {
            "unit": "C2", "group": "cedar", "site_class": "medium",
            "method": "planted", "composition": [{"species": "Cw", "percent": 100}],
            "density": 2000, "regen_delay": 1, "oaf1_pct": 15, "oaf2_pct": 5,
        },
        {
            "unit": "C3", "group": "cedar", "site_class": "poor",
            "method": "natural", "composition": [{"species": "Cw", "percent": 100}],
            "density": 2000, "regen_delay": 2, "oaf1_pct": 15, "oaf2_pct": 5,
        },
        {
            "unit": "C4", "group": "cedar", "site_class": "low",
            "method": "natural", "composition": [{"species": "Cw", "percent": 100}],
            "density": 2000, "regen_delay": 2, "oaf1_pct": 15, "oaf2_pct": 5,
            "use_untreated": True,
        },
        {
            "unit": "H1", "group": "western_hemlock", "site_class": "good",
            "method": "planted", "composition": [{"species": "Hw", "percent": 100}],
            "density": 4500, "regen_delay": 1, "oaf1_pct": 15, "oaf2_pct": 5,
        },
        {
            "unit": "H2", "group": "western_hemlock", "site_class": "medium",
            "method": "natural", "composition": [{"species": "Hw", "percent": 100}],
            "density": 4500, "regen_delay": 2, "oaf1_pct": 15, "oaf2_pct": 5,
        },
        {
            "unit": "H3", "group": "western_hemlock", "site_class": "poor",
            "method": "natural", "composition": [{"species": "Hw", "percent": 100}],
            "density": 4500, "regen_delay": 2, "oaf1_pct": 15, "oaf2_pct": 5,
        },
        {
            "unit": "H4", "group": "western_hemlock", "site_class": "low",
            "method": "natural", "composition": [{"species": "Hw", "percent": 100}],
            "density": 4500, "regen_delay": 2, "oaf1_pct": 15, "oaf2_pct": 5,
            "use_untreated": True,
        },
        {
            "unit": "M1", "group": "mountain_hemlock", "site_class": "good",
            "method": "planted", "composition": [{"species": "Hw", "percent": 100}],
            "density": 4500, "regen_delay": 1, "oaf1_pct": 15, "oaf2_pct": 5,
        },
        {
            "unit": "M2", "group": "mountain_hemlock", "site_class": "medium",
            "method": "natural", "composition": [{"species": "Hw", "percent": 100}],
            "density": 4500, "regen_delay": 2, "oaf1_pct": 15, "oaf2_pct": 5,
        },
        {
            "unit": "M3", "group": "mountain_hemlock", "site_class": "poor",
            "method": "natural", "composition": [{"species": "Hw", "percent": 100}],
            "density": 4500, "regen_delay": 2, "oaf1_pct": 15, "oaf2_pct": 5,
        },
        {
            "unit": "M4", "group": "mountain_hemlock", "site_class": "low",
            "method": "natural", "composition": [{"species": "Hw", "percent": 100}],
            "density": 4500, "regen_delay": 2, "oaf1_pct": 15, "oaf2_pct": 5,
            "use_untreated": True,
        },
        {
            "unit": "P1", "group": "pine", "site_class": "good",
            "method": "planted", "composition": [{"species": "Pl", "percent": 100}],
            "density": 1400, "regen_delay": 1, "oaf1_pct": 15, "oaf2_pct": 5,
        },
        {
            "unit": "P2", "group": "pine", "site_class": "medium",
            "method": "planted", "composition": [{"species": "Pl", "percent": 100}],
            "density": 1400, "regen_delay": 1, "oaf1_pct": 15, "oaf2_pct": 5,
        },
        {
            "unit": "P3", "group": "pine", "site_class": "poor",
            "method": "planted", "composition": [{"species": "Pl", "percent": 100}],
            "density": 1400, "regen_delay": 1, "oaf1_pct": 15, "oaf2_pct": 5,
        },
        {
            "unit": "P4", "group": "pine", "site_class": "low",
            "method": "planted", "composition": [{"species": "Pl", "percent": 100}],
            "density": 1400, "regen_delay": 1, "oaf1_pct": 15, "oaf2_pct": 5,
            "use_untreated": True,
        },
        {
            "unit": "S1", "group": "spruce", "site_class": "good",
            "method": "planted", "composition": [{"species": "Sx", "percent": 100}],
            "density": 2000, "regen_delay": 1, "oaf1_pct": 15, "oaf2_pct": 5,
        },
        {
            "unit": "S2", "group": "spruce", "site_class": "medium",
            "method": "planted", "composition": [{"species": "Sx", "percent": 100}],
            "density": 2000, "regen_delay": 1, "oaf1_pct": 15, "oaf2_pct": 5,
        },
        {
            "unit": "S3", "group": "spruce", "site_class": "poor",
            "method": "natural", "composition": [{"species": "Sx", "percent": 100}],
            "density": 2000, "regen_delay": 2, "oaf1_pct": 15, "oaf2_pct": 5,
        },
        {
            "unit": "S4", "group": "spruce", "site_class": "low",
            "method": "natural", "composition": [{"species": "Sx", "percent": 100}],
            "density": 2000, "regen_delay": 2, "oaf1_pct": 15, "oaf2_pct": 5,
            "use_untreated": True,
        },
    ]
    return {
        "slug": "tsa-10",
        "source": (
            "Kalum TSA TSR Updated Data Package March 2010 Table 23 (pp. 29, 32-33); "
            "Kalum AAC Rationale February 2011 p. 10"
        ),
        "table": "Table 23. Regeneration assumptions by analysis unit (updated March 2010)",
        "pages": [29, 32, 33],
        "site_index_thresholds": {
            "balsam": {"good": [25.0, None], "medium": [17.0, 24.99], "poor": [11.0, 16.99], "low": [None, 10.99]},
            "western_hemlock": {"good": [21.0, None], "medium": [16.0, 20.99], "poor": [9.0, 15.99], "low": [None, 8.99]},
            "mountain_hemlock": {"good": [21.0, None], "medium": [16.0, 20.99], "poor": [9.0, 15.99], "low": [None, 8.99]},
        },
        "ogsi": {
            "adjustment_m": 10.0,
            "age_threshold_years": 140.0,
            "applies_to": ["CWH_HW", "CWH_H"],
            "note": (
                "Updated DP p. 32 and p. 33: +10 m is applied to CWH western-hemlock-leading "
                "stands currently older than 140 years after harvest; the 2009 draft used a "
                "different threshold wording and is superseded. Cottonwood and low-site "
                "coniferous units use the corresponding existing natural yield table because "
                "TIPSY requires SI >= 10 (p. 33)."
            ),
        },
        "genetic_worth_pct_by_species": {},
        "rows": rows,
        "notes": [
            "The March 2010 updated data package supersedes the May 2009 draft (10ts09dp.pdf) Table 19.",
            "Regeneration delays are applied in TIPSY in the updated package (p. 29 footnote a).",
            "No genetic worth is applied: the updated package states limited Class A seed is available and tree improvement was not factored into yield curves.",
            "Low-site coniferous and cottonwood AUs are assigned the corresponding existing natural yield table rather than a TIPSY managed curve.",
        ],
    }


def parse_tsa14() -> dict:
    regimes = {
        "B1": ("B", "P50S50", [("Pl", 50), ("Sx", 50)], 1509, 2, "planted", 15, 5),
        "B2": ("B", "S70P30", [("Sx", 70), ("Pl", 30)], 1509, 2, "planted", 15, 5),
        "B3": ("B", "S50P40B10", [("Sx", 50), ("Pl", 40), ("Bl", 10)], 1509, 2, "planted", 15, 5),
        "S1": ("S", "P50S50", [("Pl", 50), ("Sx", 50)], 1555, 2, "planted", 15, 5),
        "S2": ("S", "S100", [("Sx", 100)], 1555, 2, "planted", 15, 5),
        "S3": ("S", "P70S30", [("Pl", 70), ("Sx", 30)], 940, 7, "natural", 15, 5),
        "S4": ("S", "S70P30", [("Sx", 70), ("Pl", 30)], 1555, 2, "planted", 15, 5),
        "P1": ("P", "P50S50", [("Pl", 50), ("Sx", 50)], 1555, 2, "planted", 15, 5),
        "P2": ("P", "P100", [("Pl", 100)], 1066, 2, "planted", 15, 5),
        "P3": ("P", "P90S10", [("Pl", 90), ("Sx", 10)], 940, 7, "natural", 15, 5),
    }
    rows = [
        {
            "id": key, "original_composition": original, "composition_code": code,
            "composition": [{"species": species, "percent": percent} for species, percent in comp],
            "density": density, "regen_delay": delay, "method": method,
            "oaf1_pct": oaf1, "oaf2_pct": oaf2,
        }
        for key, (original, code, comp, density, delay, method, oaf1, oaf2) in regimes.items()
    ]
    return {
        "slug": "tsa-14",
        "source": (
            "Lakes TSA TSR Data Package June 2018 Tables 21/22 (pp. 52-53), Tables 4/5 "
            "(pp. 20-22), sections 7.3.2, 8.3-8.5; Lakes AAC Rationale 2019 p. 9"
        ),
        "tables": ["Table 22 (young/future managed inputs)", "Tables 4/5 (future method weights)"],
        "pages": [20, 21, 22, 52, 53, 74, 75],
        "rows": rows,
        "future_weights": {
            "B": [{"regime": "B1", "weight": 0.80}, {"regime": "B2", "weight": 0.15}, {"regime": "B3", "weight": 0.05}],
            "S": [{"regime": "S1", "weight": 0.85}, {"regime": "S4", "weight": 0.12}, {"regime": "B3", "weight": 0.02}, {"regime": "S2", "weight": 0.01}],
            "P": [{"regime": "P1", "weight": 0.85}, {"regime": "S3", "weight": 0.07}, {"regime": "P2", "weight": 0.01}, {"regime": "P3", "weight": 0.07}],
        },
        "future_weight_source_note": (
            "B weights are Table 4 natural balsam/Douglas-fir future composition; S and P weights "
            "are Table 5 managed-stand future composition (Table 5 prints P70S30 and P90S10 for "
            "pine-leading stands, represented by Table 22 S3 natural P70S30 and P3 natural P90S10)."
        ),
        "genetic_worth_pct_by_species": {"Sx": 20.0, "Pl": 9.0, "Bl": 0.0},
        "warnings": [
            "Table 5 Spruce-leading future weights include S50P40B10 (2%) whose only Table 22 row is B3 at density 1509; retained as published.",
            "Table 22 S2 prints '2s' for delay; treated as 2 years (the planted delay in Table 22).",
            "Deciduous-leading stands are excluded from the published managed AU definition (p. 20); the model's SBS_AT AUs are mapped to the balsam/Douglas-fir future mixture with a caveat.",
        ],
        "notes": [
            "Standard OAF1 15% / OAF2 5% for all regimes (sections 7.3.2 and 8.5).",
            "Genetic worth is applied only to planted spruce (20%) and planted pine (9%); natural regimes get no genetic gain (section 8.4).",
            "Site index comes from the provincial site-productivity layer (PEM-SIBEC), section 8.3.",
        ],
    }


def parse_tsa15() -> dict:
    return {
        "slug": "tsa-15",
        "source": (
            "Lillooet TSA TSR Data Package January 2021 sections 5.3.3 (pp. 23-24), 5.15.1-5.15.2 "
            "(pp. 50-51), 6.3.1 (pp. 55-56), 6.3.2 volume table types; AAC Rationale 2023 p. 10"
        ),
        "table": "No per-AU regeneration table published; documented defaults and Table 42 genetic gain",
        "pages": [23, 24, 50, 51, 55, 56],
        "defaults": {
            "model": "TIPSY 4.4 / BatchTipsy",
            "oaf1": 0.85,
            "oaf2": 0.95,
            "regen_delay": 1,
            "planting_density": 1200,
            "method": "planted",
            "site_index_source": (
                "provincial site productivity layer (biophysical model for Lillooet because PEM "
                "failed accuracy checks), area-weighted at model-universe stand centroids by species band"
            ),
        },
        "genetic_worth_pct_by_species": {
            "Fdc": 2.0, "Fdi": 0.3, "Lw": 16.7, "Pl": 1.7, "Se": 7.1, "Ss": 0.6, "Sw": 10.5,
        },
        "minimum_harvest_age": {
            "source": "January 2021 Data Package Table 38 (p. 43): Pine minimum harvest age 60 years; Non-pine minimum harvest age 80 years.",
            "Pine": 60,
            "Non-pine": 80,
        },
        "notes": [
            "Section 5.15.1 says future managed stand composition and density come from RESULTS summaries; RESULTS is not in the public package. The rebuild uses the model AU's leading VRI species, 1200 stems/ha, planted, 1-year delay (documented default), with the caveat recorded in the contract.",
            "Section 5.3.3/5.3.3 (p. 24) says the provincial biophysical site-productivity layer supplies site indices for managed stands; raw VRI SI is not used.",
            "Standard OAF1 0.85 / OAF2 0.95 (section 6.3.1 p. 56).",
            "Table 42 average net genetic gain by species is applied to the corresponding leading species; unlisted species get zero.",
            "Table 38 p. 43 sets the minimum harvest age at 60 years for Pine-leading units and 80 years for Non-pine units; the compiled treatment ages use these published values rather than a CMAI-derived age.",
        ],
    }


def parse_tsa20() -> dict:
    def entry(comp, weight, oaf1):
        parts = {"Sx": 0.0, "Pl": 0.0, "Bl": 0.0}
        token_map = {"S": "Sx", "P": "Pl", "B": "Bl"}
        tokens = re.findall(r"([A-Za-z]+)(\d+(?:\.\d+)?)", comp)
        total = sum(float(v) for _, v in tokens)
        for code, value in tokens:
            parts[token_map[code.upper()]] += float(value) * 100.0 / total
        return {
            "composition_code": comp,
            "composition": [
                {"species": code, "percent": round(percent, 4)}
                for code, percent in parts.items()
                if percent > 0
            ],
            "weight_pct": float(weight),
            "density": 1400,
            "regen_delay": 2,
            "oaf1_pct": oaf1,
            "oaf2_pct": 5,
            "method": "planted",
        }
    rows = {
        "balsam": [entry("S5P5", 16, 20), entry("S8P2", 23, 15), entry("S75P20B05", 61, 15)],
        "spruce": [entry("P6S3B1", 10, 20), entry("S6P4", 55, 15), entry("S5P5", 35, 20)],
        "pine": [entry("S5P5", 49, 20), entry("S6P4", 51, 15)],
    }
    return {
        "slug": "tsa-20",
        "source": (
            "Morice TSA TSR Data Package July 2013 Table 16 (p. 23) and p. 24 notes; "
            "Morice AAC Rationale March 2015 pp. 14, 21"
        ),
        "table": "Table 16. Regeneration assumptions for future managed stands",
        "pages": [23, 24],
        "rows_by_leading": rows,
        "genetic_worth_pct_by_species": {"Pl": 7.176, "Sx": 17.23, "Bl": 0.0},
        "notes": [
            "Table 16 values 16/23/61, 10/55/35 and 49/51 sum to 100 within each leading group and are method-area weights, not site index or density.",
            "All planted, 2-year regen delay, 1400 stems/ha, OAF2 5%; OAF1 increases to 20% where the unit has at least 50% pine (p. 24).",
            "Genetic gain for pine is 10.4% x 69% = 7.176% (~7.2% per 2015 rationale p. 21); spruce 17.23%; unadjusted SIBEC site index for future managed stands (2015 rationale p. 21).",
            "The full-builds reference folder currently points to the April 2006 data package; the July 2013 package in data/tsr_reference/tsa-20/20tsdp13.pdf is the matching source for the 2015 rationale target.",
        ],
    }


def parse_tsa27() -> dict:
    raw_rows = [
        ("201", "Douglas fir, larch, pine good", "fdi", "good", "Fdi40Sx20Lw20Cw10Pw10", [22.1, 21.3]),
        ("203", "Douglas fir, larch, pine medium", "fdi", "medium", "Fdi40Sx20Lw20Pw15Cw05", [19.4, 18.0]),
        ("205", "Douglas fir, larch, pine poor", "fdi", "poor", "Fdi50Cw30Pw20", [17.9, 17.6]),
        ("207", "Cedar good", "cw", "good", "Cw50Sx30Fdi10Hw10", [16.2, 19.5]),
        ("209", "Cedar medium", "cw", "medium", "Cw50Sx30Fdi10Hw10", [15.9, 17.0]),
        ("211", "Cedar poor", "cw", "poor", "Cw50Sx30Fdi10Hw10", [15.5, 16.3]),
        ("213", "Hemlock good", "hw", "good", "Sx40Cw30Fdi20Hw10", [17.0, 18.1]),
        ("215", "Hemlock medium", "hw", "medium", "Sx40Cw30Fdi20Hw10", [16.0, 15.3]),
        ("217", "Hemlock poor", "hw", "poor", "Sx40Fdi30Cw20Hw10", [12.9, 13.4]),
        ("219", "Balsam, spruce good", "balsam_spruce", "good", "Sx90Bl10", [17.3, 18.6]),
        ("221", "Balsam, spruce medium", "balsam_spruce", "medium", "Sx90Bl10", [14.4, 14.4]),
        ("223", "Balsam, spruce poor", "balsam_spruce", "poor", "Sx90Bl10", [11.5, 10.6]),
        ("225", "Spruce (mixed) good", "spruce_mixed", "good", "Sx60Cw40", [19.0, 19.5]),
        ("227", "Spruce (mixed) medium", "spruce_mixed", "medium", "Sx60Cw30Fdi10", [18.4, 16.5]),
        ("229", "Spruce (mixed) poor", "spruce_mixed", "poor", "Sx50Cw40Hw10", [12.9, 13.7]),
    ]
    managed_mha = {
        "201": 65, "203": 79, "205": 88, "207": 78, "209": 84, "211": 86,
        "213": 77, "215": 86, "217": 96, "219": 71, "221": 90, "223": 120,
        "225": 65, "227": 70, "229": 100,
    }
    rows = []
    for au, description, group, site_class, comp, si_values in raw_rows:
        tokens = re.findall(r"([A-Za-z]+)(\d+)", comp)
        total = sum(int(v) for _, v in tokens)
        rows.append(
            {
                "future_au": au,
                "description": description,
                "group": group,
                "site_class": site_class,
                "composition_code": comp,
                "composition": [
                    {"species": code, "percent": float(value) * 100.0 / total}
                    for code, value in tokens
                ],
                "published_site_index_values": si_values,
                "density": 2000,
                "regen_delay": 2,
                "method": "planted",
                "oaf1_pct": 15,
                "oaf2_pct": 5,
                "managed_minimum_harvest_age": managed_mha[au],
            }
        )
    return {
        "slug": "tsa-27",
        "source": (
            "Revelstoke TSA TSR4 Data Package November 2009 Table 32 (p. 34), Table 38 "
            "(p. 38), sections 4.2.2, 4.5, 5.3-5.4; AAC Rationale July 2011 p. 10"
        ),
        "table": "Table 32. Regeneration and growth and yield assumptions by analysis unit - future managed stands",
        "pages": [29, 30, 31, 34, 35, 38],
        "rows": rows,
        "genetic_worth_pct_by_species": {"Fdi": 8.9, "Lw": 28.0, "Sx": 13.2, "Cw": 0.0, "Hw": 0.0, "Pw": 0.0, "Bl": 0.0},
        "notes": [
            "All future managed 200-series regimes: planted 100%, density 2000 stems/ha, OAF 15/5, regen delay 2 years (Table 32, p. 34).",
            "Table 32 prints two average site-index values per regime (e.g. 22.1 / 21.3); the rebuild uses the mean of the paired published values because the generic model AUs aggregate the paired inventory-site classes.",
            "Table 38 2009 base-case net genetic worth for future managed stands: Fdi 8.9%, Lw 28.0%, Sx 13.2%; all other species zero.",
            "Site-index adjustment (section 4.2.2 pp. 29-30) uses SIBEC/PEM and growth-intercept adjusted inventory values; Table 27 reports the adjusted SI averages.",
            "Table 40 (pp. 33-34) publishes managed minimum harvest ages for the 200-series future managed units; the paired natural-age-class values are averaged and used as the treatment minimum ages.",
        ],
    }


def parse_tsa31() -> dict:
    raw_rows = [
        {
            "unit": "FD Good", "group": "FD", "rating": "good", "site_index": 30.0, "regen_delay": 1,
            "planted_density": 1200, "natural_density": 250, "total_density": 1450,
            "planted_composition": {"FDC": 80, "CW": 20},
            "composition": {"FDC": 65, "CW": 20, "HW": 15},
        },
        {
            "unit": "FD Medium", "group": "FD", "rating": "medium", "site_index": 23.0, "regen_delay": 1,
            "planted_density": 1000, "natural_density": 216, "total_density": 1216,
            "planted_composition": {"FDC": 80, "CW": 20},
            "composition": {"FDC": 67, "CW": 17, "HW": 9, "BA": 7},
        },
        {
            "unit": "FD Poor", "group": "FD", "rating": "poor", "site_index": 16.0, "regen_delay": 1,
            "planted_density": 1000, "natural_density": 866, "total_density": 1866,
            "planted_composition": {"FDC": 86, "CW": 14},
            "composition": {"FDC": 85, "CW": 9, "HW": 6},
        },
        {
            "unit": "Cw/SX Good/Medium", "group": "Cw/Sx", "rating": "good_medium", "site_index": 26.0, "regen_delay": 1,
            "planted_density": 600, "natural_density": 1200, "total_density": 1802,
            "planted_composition": {"CW": 50, "FDC": 20, "BA": 9, "SX": 21},
            "composition": {"CW": 37, "FDC": 22, "BA": 21, "HW": 20},
        },
        {
            "unit": "Cw/Sx Poor", "group": "Cw/Sx", "rating": "poor", "site_index": 16.0, "regen_delay": 1,
            "planted_density": 600, "natural_density": 1913, "total_density": 2913,
            "planted_composition": {"SX": 84, "CW": 7, "YC": 5, "FDC": 4},
            "composition": {"SX": 46, "BA": 41, "CW": 8, "HW": 5},
        },
        {
            "unit": "Hw/Ba Good", "group": "Hw/Ba", "rating": "good", "site_index": 29.0, "regen_delay": 1,
            "planted_density": 350, "natural_density": 2707, "total_density": 3057,
            "planted_composition": {"BA": 70, "FDC": 5, "CW/YC": 25},
            "composition": {"BA": 28, "HW": 28, "FDC": 21, "CW/YC": 23},
        },
        {
            "unit": "Hw/Ba Medium", "group": "Hw/Ba", "rating": "medium", "site_index": 21.0, "regen_delay": 1,
            "planted_density": 400, "natural_density": 1938, "total_density": 2338,
            "planted_composition": {"BA": 76, "YC/CW": 7, "FDC": 8, "SX": 9},
            "composition": {"BA": 50, "YC": 20, "FDC": 15, "SX/HW": 15},
        },
        {
            "unit": "Hw/Ba Poor", "group": "Hw/Ba", "rating": "poor", "site_index": 16.0, "regen_delay": 2,
            "planted_density": 600, "natural_density": 2396, "total_density": 2996,
            "planted_composition": {"BA": 79, "SX": 6, "YC": 15},
            "composition": {"BA": 61, "SX": 18, "YC": 11, "HM/HW": 10},
        },
    ]
    return {
        "slug": "tsa-31",
        "source": (
            "Soo TSA TSR Data Package September 2008 Table 17 (p. 30), Table 4 (p. 18), "
            "section 6.3.5 p. 31; Soo AAC Rationale May 2011 pp. 17, 31"
        ),
        "table": "Table 17. Regeneration regimes for managed stands",
        "pages": [18, 30, 31],
        "rows": raw_rows,
        "site_index_adjustment": {
            "note": (
                "2011 rationale p. 17: SIA-adjusted site index increased regenerated Douglas-fir "
                "by 7.8 m and western hemlock by 7.2 m; Table 17 average site index values already "
                "reflect the adjusted managed-stand levels."
            )
        },
        "notes": [
            "Table 17 reports planted stems/ha, natural ingress stems/ha, total stems/ha, and final species composition percentages; the rebuild uses total stems/ha and final composition as the TIPSY mixed-species regime.",
            "OAF1/OAF2 are not printed in Table 17; standard 0.85/0.95 is used and recorded as a residual caveat.",
            "Section 6.3.5 says Class A seed will be used for Cedar, Fir and Spruce but numeric genetic gains were deferred to the final analysis report (not in the public data package); zero genetic worth is used and recorded as a residual caveat.",
            "The current model has 33 generic AUs from 11 strata x 3 SI levels; they are mapped to the 8 published regimes by leading species group and AU SI level. AU 3103007 (MH_B high) contains 2,770 UNK_SX polygons (SX, SI 21, 11,890 ha THLB) and is mapped to Cw/Sx Good/Medium rather than balsam.",
        ],
    }


def parse_tsa38() -> dict:
    path = BUILDS / "tsa-38" / "reference" / "38tsdp15_final.pdf"
    rows = []
    pattern = re.compile(
        r"^(East|West|Clayoquot)\s+(.+?)\s+([GMP])\s+([A-Za-z0-9.]+)\s+"
        r"(\d+)\s+(\d+)\s+(\d+)\s+(\w+)\s+(\d+)$"
    )
    with pdfplumber.open(path) as pdf:
        text = pdf.pages[40].extract_text() or ""
    for line in (item.strip() for item in text.splitlines() if item.strip()):
        match = pattern.match(line)
        if not match:
            continue
        zone, leading, rating, comp, delay, oaf1, oaf2, method, density = match.groups()
        tokens = re.findall(r"([A-Za-z]+)([0-9.]+)", comp)
        rows.append(
            {
                "zone": zone,
                "leading": leading,
                "rating": rating,
                "composition_code": comp,
                "composition": [
                    {"species": code.capitalize(), "percent": float(value)}
                    for code, value in tokens
                ],
                "regen_delay": int(delay),
                "oaf1_pct": int(oaf1),
                "oaf2_pct": int(oaf2),
                "method": "planted" if method.lower().startswith("plant") else "natural",
                "density": int(density),
            }
        )
    if len(rows) != 38:
        raise RuntimeError(f"TSA 38 Table 27 parsed {len(rows)} rows, expected 38")
    return {
        "slug": "tsa-38",
        "source": (
            "Arrowsmith TSA TSR Data Package September 2015 Table 27 (pp. 39-41), "
            "Table 28 (p. 42), pp. 18, 38-43; AAC Rationale 2018 p. 11"
        ),
        "table": "Table 27. Regeneration assumptions for future managed stands",
        "pages": [18, 39, 40, 41, 42, 43],
        "rows": rows,
        "growth_rating_site_index": {
            "cedar": {"site_index_source": "provincial", "good": [22.0, None], "medium": [15.0, 21.99], "poor": [None, 14.99]},
            "douglas_fir": {"site_index_source": "provincial", "good": [33.0, None], "medium": [30.5, 32.99], "poor": [None, 30.49]},
            "hemlock_balsam": {"site_index_source": "provincial", "good": [27.5, None], "medium": [24.0, 27.49], "poor": [None, 23.99]},
            "spruce": {"site_index_source": "provincial", "good": [29.5, None], "medium": [None, 29.49]},
        },
        "genetic_worth_pct_future_effective": {
            "Fd": 11.0, "Fdc": 11.0, "Cw": 9.5, "Hw": 14.0, "Yc": 10.08,
            "Ss": 0.0, "Ba": 0.0, "Pw": 0.0, "Pl": 0.0, "Dr": 0.0,
        },
        "notes": [
            "Table 27 future managed regimes: all planted, 2-year delay, OAF1 15; OAF2 10% for East Douglas-fir and 5% otherwise; densities 1000 (1600 red alder).",
            "Future effective genetic worth = Table 28 genetic worth x select-seed availability: Fd 11% x 100% = 11%; Cw 10% x 95% = 9.5%; Hw 14% x 100% = 14%; Yc 21% x 48% = 10.08%; spruce/balsam 0%.",
            "The model AUs do not carry East/West/Clayoquot TSB zone; the rebuild maps CDF_FDC to East, CWH_YC to Clayoquot Cedar, and other CWH AUs to West, and records the zone collapse as a caveat.",
            "Table 27 East Cedar P prints Cw70Hw20Hw10; duplicate Hw entries are combined to Hw30 (sum 100).",
            "Table 25/26 old/contemporary regimes are not separately represented in the single-treated-curve lane model; the future Table 27 curve is used for the managed transition with a caveat.",
        ],
    }


def parse_tsa43() -> dict:
    # Table A-9 printed rows; managed analysis units used for future/planted curves are 201, 203, 205, 207.
    rows = [
        {"units": [1, 201], "name": "Pure Hemlock Poor/Med Thrifty", "composition": {"H": 50, "Pl": 50}, "free_growing_density": 900, "initial_density": 1100},
        {"units": [2], "name": "Pure Hemlock Poor/Med Old", "composition": {"H": 40, "B": 40, "S": 10, "Pl": 10}, "free_growing_density": 900, "initial_density": 1100},
        {"units": [3, 203], "name": "Pure Hemlock Good Thrifty", "composition": {"H": 40, "B": 40, "S": 10, "Pl": 10}, "free_growing_density": 900, "initial_density": 1100},
        {"units": [4], "name": "Pure Hemlock Good Old", "composition": {"H": 50, "Pl": 50}, "free_growing_density": 900, "initial_density": 1100},
        {"units": [5, 21, 205], "name": "Pure Balsam Poor/Med Thrifty", "composition": {"B": 40, "H": 40, "S": 20}, "free_growing_density": 850, "initial_density": 1000},
        {"units": [6, 22], "name": "Pure Balsam Poor/Med Old", "composition": {"B": 40, "H": 40, "S": 20}, "free_growing_density": 850, "initial_density": 1000},
        {"units": [7, 23, 207], "name": "Pure Balsam Good Thrifty", "composition": {"B": 40, "S": 40, "H": 20}, "free_growing_density": 850, "initial_density": 1000},
        {"units": [8, 24], "name": "Pure Balsam Good Old", "composition": {"B": 40, "S": 40, "H": 20}, "free_growing_density": 850, "initial_density": 1000},
        {"units": [9, 209], "name": "Pure Pine Poor/Med Thrifty", "composition": {"Pl": 50, "S": 50}, "free_growing_density": 1000, "initial_density": 1200},
        {"units": [10], "name": "Pure Pine Poor/Med Old", "composition": {"Pl": 100}, "free_growing_density": 1000, "initial_density": 1200},
        {"units": [11, 211], "name": "Pure Pine Good Thrifty", "composition": {"Pl": 40, "H": 40, "S": 20}, "free_growing_density": 1000, "initial_density": 1200},
        {"units": [12], "name": "Pure Pine Good Old", "composition": {"Pl": 40, "H": 40, "S": 20}, "free_growing_density": 1000, "initial_density": 1200},
        {"units": [13, 25, 213], "name": "H/B/Cw Poor/Med Thrifty", "composition": {"H": 50, "B": 50}, "free_growing_density": 900, "initial_density": 1100},
        {"units": [14, 26], "name": "H/B/Cw Poor/Med Old", "composition": {"H": 50, "B": 50}, "free_growing_density": 900, "initial_density": 1100},
        {"units": [15, 27, 215], "name": "H/B/Cw Good Thrifty", "composition": {"H": 40, "B": 40, "S": 20}, "free_growing_density": 900, "initial_density": 1000},
        {"units": [16, 28], "name": "H/B/Cw Good Old", "composition": {"H": 40, "B": 40, "S": 20}, "free_growing_density": 900, "initial_density": 1000},
        {"units": [17, 217], "name": "Spruce mix P/M/G Thrifty", "composition": {"S": 50, "B": 50}, "free_growing_density": 900, "initial_density": 1000},
        {"units": [18], "name": "Spruce mix P/M/G Old", "composition": {"S": 50, "B": 50}, "free_growing_density": 900, "initial_density": 1000},
        {"units": [19, 219], "name": "Pine mix P/M/G Thrifty", "composition": {"S": 40, "B": 40, "H": 20}, "free_growing_density": 900, "initial_density": 1000},
        {"units": [20], "name": "Pine mix P/M/G Old", "composition": {"S": 50, "B": 50}, "free_growing_density": 900, "initial_density": 1000},
    ]
    code_map = {"H": "Hw", "B": "Bl", "S": "Sx", "Pl": "Pl"}
    for row in rows:
        total = sum(row["composition"].values())
        row["composition_species"] = [
            {"species": code_map[code], "percent": value * 100.0 / total}
            for code, value in row["composition"].items()
        ]
        row["regen_delay"] = 3
        row["method"] = "planted"
        row["oaf1_pct"] = 15
        row["oaf2_pct"] = 5
    return {
        "slug": "tsa-43",
        "source": (
            "Nass TSA TSR Analysis Report June 2001 Table A-9 (p. 114), section A.3.2.3 "
            "(p. 115); AAC Rationale 2002 p. 13; 2013 postponement order (2002 AAC/landbase remain in effect)"
        ),
        "table": "Table A-9. Regeneration assumptions for existing stand analysis unit",
        "pages": [114, 115],
        "rows": rows,
        "managed_analysis_units": {"201": 1, "203": 3, "205": 5, "207": 7},
        "genetic_worth_pct_by_species": {"Pl": 2.0, "Hw": 0.0, "Bl": 0.0, "Sx": 0.0},
        "notes": [
            "All Table A-9 rows are Plant 100%, 3-year regeneration delay, OAF1 15% / OAF2 5%; densities are initial-density values (second number; first is free-growing results density).",
            "2002 analysis report p. 115: only planted pine has genetic worth, 2% applied to the pine component.",
            "2002 analysis report section A.3.2.1 says managed stand SI came from inventory site index with SiteTools species conversions, no OGSI adjustment; the 2019 data package proposes the provincial biophysical layer and RESULTS, but docs/TSR_NASS.md records that the 2013 postponement kept the 2002 AAC/landbase in effect.",
            "Managed rows 201/203 (pure Hw/Hm) and 205/207 (pure Ba/Bl) are used for the model's hemlock and balsam strata; the model's 6 generic strata do not separately represent pine, spruce mix, or H/B/Cw leading types.",
        ],
    }


PARSERS = {
    "tsa-10_table23.json": parse_tsa10,
    "tsa-14_tables21_22.json": parse_tsa14,
    "tsa-15_documented_defaults.json": parse_tsa15,
    "tsa-20_table16.json": parse_tsa20,
    "tsa-27_table32.json": parse_tsa27,
    "tsa-31_table17.json": parse_tsa31,
    "tsa-38_table27.json": parse_tsa38,
    "tsa-43_table_a9.json": parse_tsa43,
}

SITEPROD_BANDS = {
    "tsa-14": ["SX", "PL", "BL"],
    "tsa-15": ["FD", "PL", "BL", "SE", "SW", "SX", "PA", "PY"],
    "tsa-20": ["SX", "PL", "BL"],
    "tsa-38": ["CW", "FD", "HW", "BA", "YC", "PW", "SS", "PL", "DR"],
}


def sample_siteprod_species(slug: str, bands: list[str]) -> pd.DataFrame:
    code = slug.split("-")[1]
    gpkg = WORKSPACE / f"tsa{code}-tsr-instance" / "output" / f"tsa{code}_model_universe_official.gpkg"
    raster = BUILDS / slug / "data" / "external" / "bc" / "siteprod" / "siteprod.tif"
    bandmap = json.loads((raster.parent / "siteprod.bandmap.json").read_text(encoding="utf-8"))
    band_numbers = bandmap["bands_1_based"]
    frame = gpd.read_file(
        gpkg,
        columns=["FEATURE_ID", "au_id", "AREA_HA", "THLB_HA", "SITE_INDEX", "SPECIES_CD_1"],
        engine="pyogrio",
    )
    centroids = frame.geometry.centroid
    xs = centroids.x.to_numpy()
    ys = centroids.y.to_numpy()
    au = frame["au_id"].to_numpy(dtype=int)
    area = pd.to_numeric(frame["AREA_HA"], errors="coerce").fillna(0.0).to_numpy(dtype=float)
    thlb = pd.to_numeric(frame["THLB_HA"], errors="coerce").fillna(0.0).to_numpy(dtype=float)
    rows = []
    with rasterio.open(raster) as source:
        nodata = source.nodata
        for band in bands:
            if band not in band_numbers:
                continue
            values = np.empty(len(frame), dtype=float)
            # sample in chunks to keep memory modest on the largest TSA
            for start in range(0, len(frame), 50000):
                stop = min(start + 50000, len(frame))
                coords = list(zip(xs[start:stop], ys[start:stop]))
                sampled = np.asarray(
                    [row[0] for row in source.sample(coords, indexes=band_numbers[band])],
                    dtype=float,
                )
                values[start:stop] = sampled
            values[(values <= 0) | (values > 60)] = np.nan
            if nodata is not None:
                values[values == nodata] = np.nan
            sample = pd.DataFrame({"au_id": au, "area": area, "thlb": thlb, "value": values})
            for au_id, group in sample.groupby("au_id"):
                ok = group["value"].notna() & (group["area"] > 0)
                if not ok.any():
                    continue
                rows.append(
                    {
                        "au_id": int(au_id),
                        "band": band,
                        "siteprod_si": round(float(np.average(group.loc[ok, "value"], weights=group.loc[ok, "area"])), 2),
                        "valid_area_ha": round(float(group.loc[ok, "area"].sum()), 1),
                        "area_ha": round(float(group["area"].sum()), 1),
                        "valid_thlb_ha": round(float(group.loc[ok, "thlb"].sum()), 1),
                        "thlb_ha": round(float(group["thlb"].sum()), 1),
                    }
                )
    return pd.DataFrame(rows).sort_values(["au_id", "band"]).reset_index(drop=True)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--siteprod", action="store_true", help="also sample provincial site-productivity raster")
    args = parser.parse_args()
    for name, parser_fn in PARSERS.items():
        _write(name, parser_fn())
    if args.siteprod:
        for slug, bands in SITEPROD_BANDS.items():
            table = sample_siteprod_species(slug, bands)
            path = OUT / f"{slug}_siteprod_au_species_si.csv"
            table.to_csv(path, index=False)
            print(f"wrote data/tsr_regeneration_assumptions/{path.name} ({len(table)} rows)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
