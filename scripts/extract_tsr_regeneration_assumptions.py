#!/usr/bin/env python3
"""Extract the published TSR regeneration assumptions for the six audited TSAs.

The extraction records the published TSR regeneration assumptions from the TSR
data packages and writes machine-readable JSON records under
``data/tsr_regeneration_assumptions``. TSA 02, 17, 25 and 30 tables are parsed
from the PDFs directly; TSA 04 Table 29 is transcribed from the p.49 PDF table
because its multi-line method/species cells and duplicate unit 29 are easier to
audit as an explicit structured record, and TSA 22 records the rationale/default
assumptions because the 2022 TSR does not publish a per-AU table.  ``--siteprod``
also samples the provincial site-productivity raster at the official
model-universe stand centroids, area-weighted per analysis unit, for TSA 22 and
TSA 25 (the two TSAs whose TSRs require the provincial site-productivity layer
for distinct managed curves).

Usage:
    python scripts/extract_tsr_regeneration_assumptions.py
    python scripts/extract_tsr_regeneration_assumptions.py --siteprod
"""

from __future__ import annotations

import argparse
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd
import pdfplumber
import rasterio

ROOT = Path(__file__).resolve().parents[1]
WORKSPACE = ROOT.parent
OUT = ROOT / "data" / "tsr_regeneration_assumptions"
BUILDS = ROOT / "full-builds"
REFS = ROOT / "data" / "tsr_reference"


def _write(name: str, payload: dict) -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / name).write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"wrote data/tsr_regeneration_assumptions/{name}")


def parse_tsa02() -> dict:
    """Parse TSA 02 Table 21 (Boundary TSA data package, pp. 34-35)."""

    path = BUILDS / "tsa-02" / "reference" / "02ts11dp.pdf"
    centers = {
        "Fd": 274.35, "Cw": 302.8, "Hw": 331.1, "B": 359.5,
        "S": 387.8, "P": 416.2, "Lw": 444.55, "Decid": 478.45,
    }
    rows = []
    with pdfplumber.open(path) as pdf:
        for page_number in (38, 39):
            words = sorted(
                (w for w in pdf.pages[page_number - 1].extract_words() if 120 < w["top"] < 640),
                key=lambda w: (w["top"], w["x0"]),
            )
            clusters: list[list[dict]] = []
            for word in words:
                if not clusters or abs(word["top"] - clusters[-1][0]["top"]) > 3:
                    clusters.append([word])
                else:
                    clusters[-1].append(word)
            for cluster in clusters:
                cluster = sorted(cluster, key=lambda w: w["x0"])
                first = cluster[0]
                if not re.match(r"^[A-Za-z0-9]+_[A-Za-z0-9]+$", first["text"]):
                    continue
                si_parts: list[str] = []
                delay: list[str] = []
                density: list[str] = []
                composition: dict[str, int] = {}
                for word in cluster[1:]:
                    centre = (word["x0"] + word["x1"]) / 2
                    if 135 < word["x0"] < 170:
                        si_parts.append(word["text"])
                    elif 175 < word["x0"] < 215:
                        delay.append(word["text"])
                    elif 215 < word["x0"] < 260:
                        density.append(word["text"])
                    else:
                        key = min(centers, key=lambda k: abs(centers[k] - centre))
                        if abs(centers[key] - centre) < 22:
                            composition[key] = int(word["text"])
                if not (si_parts and delay and density):
                    continue
                rows.append(
                    {
                        "name": first["text"],
                        "site_index": float("".join(si_parts).replace(" ", "")),
                        "regen_delay": float(delay[0]),
                        "density": int("".join(density).replace(",", "")),
                        "composition": {k: v for k, v in composition.items() if v > 0},
                    }
                )
    if len(rows) < 44:
        raise RuntimeError(f"TSA 02 Table 21 parsed only {len(rows)} rows")
    return {
        "slug": "tsa-02",
        "source": "fresh-tsa-portal/full-builds/tsa-02/reference/02ts11dp.pdf",
        "table": "Table 21. Regeneration assumptions for managed stand analysis units",
        "pages": [34, 35],
        "rows": rows,
        "notes": [
            "Species percentages are parsed by PDF x-coordinate against the Fd/Cw/Hw/B/S/P/Lw/Decid columns.",
            "OAF1 15% and OAF2 5% are the standard base-case values (Section 7.3.4); Table 22 gives proportionate genetic worth Fdi 2.3%, Lw 20.4%, Pli 6.4%, Sx 10.1%.",
            "The TSR states a moderate Armillaria supplement for ICH Douglas-fir-leading stands but publishes no numerical OAF; that residual is recorded in the contract caveats.",
        ],
    }


def parse_tsa04() -> dict:
    """Record TSA 04 Table 29 (Cassiar data package, p. 49) with interpretation notes."""

    regimes = {
        1: (2, 18, 5, [("Plant", 100, [("Sw", 60), ("Pl", 40)], 1200)]),
        2: (2, 18, 5, [("Plant", 100, [("Sw", 60), ("Pl", 40)], 1200)]),
        3: (2, 18, 5, [("Plant", 100, [("Sw", 80), ("Pl", 20)], 1200)]),
        4: (2, 18, 5, [("Plant", 100, [("Pl", 50), ("Sw", 50)], 1200)]),
        5: (2, 18, 5, [("Plant", 100, [("Pl", 50), ("Sw", 50)], 1200)]),
        6: (2, 18, 5, [("Plant", 60, [("Pl", 100)], 1200), ("Natural", 40, [("Pl", 100)], 5000)]),
        7: (2, 18, 5, [("Plant", 100, [("Sw", 50), ("Pl", 50)], 1200)]),
        8: (2, 18, 5, [("Plant", 100, [("Sw", 50), ("Pl", 50)], 1200)]),
        9: (2, 18, 5, [("Plant", 100, [("Sw", 50), ("Pl", 50)], 1200)]),
        10: (2, 18, 5, [("Plant", 80, [("Sw", 80), ("Pl", 20)], 1200), ("Natural", 20, [("Hw", 80), ("Bl", 20)], 4000)]),
        11: (2, 18, 5, [("Plant", 80, [("Sw", 80), ("Pl", 20)], 1200), ("Natural", 20, [("Hw", 80), ("Bl", 20)], 4000)]),
        12: (2, 18, 5, [("Plant", 80, [("Sw", 100)], 1200), ("Natural", 20, [("Hw", 100)], 4000)]),
        21: (2, 18, 5, [("Plant", 100, [("Sw", 60), ("Pl", 40)], 1200)]),
        22: (2, 18, 5, [("Plant", 100, [("Sw", 60), ("Pl", 40)], 1200)]),
        23: (2, 18, 5, [("Plant", 100, [("Sw", 80), ("Pl", 20)], 1200)]),
        24: (2, 18, 5, [("Plant", 100, [("Pl", 50), ("Sw", 50)], 1200)]),
        25: (2, 18, 5, [("Plant", 100, [("Pl", 50), ("Sw", 50)], 1200)]),
        26: (2, 18, 5, [("Plant", 60, [("Pl", 100)], 1200), ("Natural", 40, [("Pl", 100)], 5000)]),
        27: (2, 18, 5, [("Plant", 100, [("Sw", 50), ("Pl", 50)], 1200)]),
        28: (2, 18, 5, [("Plant", 100, [("Sw", 50), ("Pl", 50)], 1200)]),
        29: (2, 18, 5, [("Plant", 100, [("Sw", 50), ("Pl", 50)], 1200)]),
    }
    rows = [
        {
            "analysis_units": [unit],
            "regen_delay": delay,
            "oaf1_pct": oaf1,
            "oaf2_pct": oaf2,
            "methods": [
                {
                    "method": method,
                    "percent": percent,
                    "composition": [{"species": code, "percent": pct} for code, pct in composition],
                    "initial_density": density,
                }
                for method, percent, composition, density in methods
            ],
        }
        for unit, (delay, oaf1, oaf2, methods) in regimes.items()
    ]
    # collapse groups that share identical regimes into the published unit labels
    grouped: dict[str, dict] = {}
    for unit, (delay, oaf1, oaf2, methods) in regimes.items():
        key = json.dumps([delay, oaf1, oaf2, methods], sort_keys=True)
        grouped.setdefault(key, {"analysis_units": [], "regen_delay": delay, "oaf1_pct": oaf1, "oaf2_pct": oaf2, "methods": [
            {"method": m, "percent": pct, "composition": [{"species": c, "percent": pc} for c, pc in comp], "initial_density": den}
            for m, pct, comp, den in methods
        ]})["analysis_units"].append(unit)
    return {
        "slug": "tsa-04",
        "source": "fresh-tsa-portal/full-builds/tsa-04/reference/04tsdp13.pdf",
        "table": "Table 29. Regeneration assumptions by analysis unit",
        "page": 49,
        "rows": list(grouped.values()),
        "table8_classes": {
            "coastal": {
                "Spruce": {"good": [25.1, None], "medium": [17.1, 25.0], "poor": [None, 17.0]},
                "Pine": {"good": [19.1, None], "medium": [14.6, 19.0], "poor": [None, 14.5]},
                "Balsam": {"good": [16.1, None], "medium": [13.1, 16.0], "poor": [None, 13.0]},
                "Hemlock": {"good": [17.1, None], "medium": [14.1, 17.0], "poor": [None, 14.0]},
            },
            "interior": {
                "Spruce": {"good": [25.1, None], "medium": [17.1, 25.0], "poor": [None, 17.0]},
                "Pine": {"good": [19.1, None], "medium": [14.6, 19.0], "poor": [None, 14.5]},
                "Balsam": {"good": [16.1, None], "medium": [13.1, 16.0], "poor": [None, 13.0]},
            },
        },
        "notes": [
            "The published table prints unit 29 twice with different regeneration delays (row 9,29 says 2 years; the final duplicate row says 3 years). The first occurrence (2 years) is used and the duplicate is recorded as a TSR table anomaly.",
            "For multi-species natural rows the first-line density is treated as the method total split by the published species percentages; this keeps the published 80/20 composition (Hw/Bl) and the Table 29 comment range of 2000-5000 total stems/ha.",
            "OAF1 18% (0.82) and OAF2 5% (0.95) as published; no genetic gain (Section 7.3.2 states no Class A seedlots transfer to Cassiar).",
        ],
    }


def parse_tsa17() -> dict:
    """Parse TSA 17 Appendix A silviculture analysis units (pp. 48-49)."""

    path = BUILDS / "tsa-17" / "reference" / "robson_valley_tsa_data_package.pdf"
    with pdfplumber.open(path) as pdf:
        text = pdf.pages[53].extract_text() + "\n" + pdf.pages[54].extract_text()
    records: list[dict] = []
    current: dict | None = None
    for raw in text.splitlines():
        line = " ".join(raw.split())
        match = re.match(r"^(\d+)\s+([A-Z])_([123])_(ESSF|ICH|SBS)\s+(.*)$", line)
        if match:
            if current:
                records.append(current)
            current = {
                "au": int(match.group(1)),
                "unit": f"{match.group(2)}_{match.group(3)}_{match.group(4)}",
                "letter": match.group(2),
                "number": int(match.group(3)),
                "zone": match.group(4),
                "rest": match.group(5),
            }
            continue
        if current is not None and re.match(r"^[A-Z]$", line):
            current["rest"] += " " + line
    if current:
        records.append(current)
    rows = []
    for record in records:
        tokens = record["rest"].split()
        method = None
        while tokens and tokens[-1] in ("P", "N", "PLANT", "NATURAL"):
            token = tokens.pop()
            method = method or token
        if len(tokens) < 7:
            raise RuntimeError(f"malformed TSA 17 Appendix A row: {record}")
        oaf2 = float(tokens.pop())
        oaf1 = float(tokens.pop())
        util = float(tokens.pop())
        spc2_gw = float(tokens.pop())
        spc1_gw = float(tokens.pop())
        site_index = float(tokens.pop())
        regen_delay = float(tokens[0])
        stocking = int(float(tokens[1]))
        pairs = tokens[2:]
        if len(pairs) % 2:
            raise RuntimeError(f"odd species tokens in TSA 17 row: {record}")
        composition = [
            {"species": pairs[index], "percent": int(float(pairs[index + 1]))}
            for index in range(0, len(pairs), 2)
        ]
        rows.append(
            {
                "au": record["au"],
                "unit": record["unit"],
                "letter": record["letter"],
                "number": record["number"],
                "zone": record["zone"],
                "site_index": site_index,
                "regen_delay": regen_delay,
                "stocking": stocking,
                "composition": composition,
                "spc1_gw": spc1_gw,
                "spc2_gw": spc2_gw,
                "util": util,
                "oaf1": oaf1,
                "oaf2": oaf2,
                "method": method or "P",
            }
        )
    if len(rows) != 61:
        raise RuntimeError(f"TSA 17 Appendix A parsed {len(rows)} rows, expected 61")
    return {
        "slug": "tsa-17",
        "source": "fresh-tsa-portal/full-builds/tsa-17/reference/robson_valley_tsa_data_package.pdf",
        "table": "Appendix A. Silviculture Analysis Units - Robson Valley TSA",
        "pages": [48, 49],
        "rows": rows,
        "notes": [
            "Species, composition, stocking, regeneration delay, site index, genetic worth and OAF values are the published Appendix A values.",
            "The spatial spruce-weevil and Armillaria OAFs discussed in Sections 6.5.8.1-6.5.8.2 are not tabulated per unit; Appendix A's published OAF1 .85 / OAF2 .95 per unit is used and the residual is recorded in the contract caveats.",
        ],
    }


def parse_tsa25() -> dict:
    """Parse TSA 25 Table 19 (Haida Gwaii data package, p. 50)."""

    path = BUILDS / "tsa-25" / "reference" / "Haida_Gwaii_TSR_data_package_nov_2011.pdf"
    rows: list[dict] = []
    with pdfplumber.open(path) as pdf:
        tables = pdf.pages[49].extract_tables()
    table = tables[0]
    species_left = species_right = None
    for row in table:
        if not row:
            continue
        left_species, right_species = row[1] if len(row) > 1 else None, row[11] if len(row) > 11 else None
        if left_species and "SI" in str(left_species):
            species_left = re.sub(r"\s*SI.*", "", str(left_species).strip())
        if right_species and "SI" in str(right_species):
            species_right = re.sub(r"\s*SI.*", "", str(right_species).strip())
        def parse_side(species: str | None, range_cell, stems_cell, si_cell) -> None:
            if not species or not range_cell or not stems_cell or not si_cell:
                return
            label = str(range_cell).replace(" ", "").strip()
            if label.startswith("PLSI"):
                return
            if not stems_cell or not si_cell:
                return
            try:
                stems = int(str(stems_cell).replace(",", "").strip())
                si = float(str(si_cell).strip())
            except (TypeError, ValueError):
                return
            rows.append(
                {
                    "species": species.strip(),
                    "site_index_class": label,
                    "average_stems_per_ha": stems,
                    "average_site_index": si,
                }
            )
        last_pl = len(row) > 15 and row[11] and str(row[11]).strip().startswith("PL SI 5")
        parse_side(species_left, row[1] if len(row) > 1 else None, row[3] if len(row) > 3 else None, row[5] if len(row) > 5 else None)
        if not last_pl:
            parse_side(species_right, row[11] if len(row) > 11 else None, row[13] if len(row) > 13 else None, row[15] if len(row) > 15 else None)
        if last_pl:
            try:
                rows.append(
                    {
                        "species": "PL",
                        "site_index_class": "SI5",
                        "average_stems_per_ha": int(str(row[13]).replace(",", "").strip()),
                        "average_site_index": float(str(row[15]).strip()),
                    }
                )
            except (TypeError, ValueError):
                pass
    # dedupe by (species,class) preserving order; fallback to stored 33-row table if PDF layout changes
    seen = set()
    unique = []
    for row in rows:
        key = (row["species"], row["site_index_class"])
        if key in seen:
            continue
        seen.add(key)
        unique.append(row)
    expected = [
        ("CW", "10to15"), ("CY", "10to15"), ("HM", "10to15"), ("HW", "10to15"), ("PL", "10to15"), ("PLC", "10to15"), ("SS", "10to15"), ("YC", "10to15"),
        ("CW", "16to20"), ("CY", "16to20"), ("DR", "16to20"), ("HW", "16to20"), ("PL", "16to20"), ("PLC", "16to20"), ("SS", "16to20"), ("YC", "16to20"),
        ("CW", "21to25"), ("DR", "21to25"), ("HW", "21to25"), ("PL", "21to25"), ("PLC", "21to25"), ("SS", "21to25"), ("YC", "21to25"),
        ("CW", "26to30"), ("DR", "26to30"), ("HW", "26to30"), ("SS", "26to30"),
        ("CW", "31to40"), ("DR", "31to40"), ("HW", "31to40"), ("SS", "31to40"), ("PL", "SI5"),
    ]
    if len(unique) != len(expected) or {(r["species"], r["site_index_class"]) for r in unique} != set(expected):
        raise RuntimeError(f"TSA 25 Table 19 parse did not reproduce the 32 published rows: {unique}")
    return {
        "slug": "tsa-25",
        "source": "fresh-tsa-portal/full-builds/tsa-25/reference/Haida_Gwaii_TSR_data_package_nov_2011.pdf",
        "table": "Table 19. Regeneration model for existing and future managed stands",
        "page": 50,
        "rows": unique,
        "notes": [
            "Table 19 explicitly says its values are grouped by site-index class for reporting purposes only; the rebuild uses it as the published species/site-class density model for the coarse model analysis units.",
            "OAF1 0.85 / OAF2 0.95, regeneration delay 0, planted regeneration and no genetic worth (Sections 6.0, 5.0 and 'Gene resources-use of select seed').",
            "Site index is sampled from the provincial site-productivity layer per TSR Section 5.0 (SIBEC/TEM/SIA schema), not from the low VRI inventory site index.",
        ],
    }


def parse_tsa30() -> dict:
    """Parse TSA 30 Table 17 (Fraser data package, p. 18)."""

    path = BUILDS / "tsa-30" / "reference" / "30ts03dp.pdf"
    with pdfplumber.open(path) as pdf:
        table = pdf.pages[20].extract_tables()[0]
    rows = []
    for row in table:
        if not row or not row[0] or row[0] == "Analysis unit" or row[1] == "Site":
            continue
        name = str(row[0]).strip()
        if name == "Alder":
            rows.append(
                {
                    "analysis_unit": "Alder",
                    "site_index_band": "All",
                    "regen_delay": float(row[2]),
                    "oaf1_pct": float(row[3]),
                    "oaf2_pct": float(row[4]),
                    "method": str(row[5]).strip().lower(),
                    "method_percent": float(row[6]),
                    "species": [
                        {"code": code, "percent": int(float(pct))}
                        for code, pct in zip(str(row[7]).split(), str(row[8]).split())
                    ],
                    "density": int(float(str(row[9]).split()[0])),
                }
            )
            continue
        if not row[2] or not str(row[2]).strip().isdigit():
            continue
        rows.append(
            {
                "analysis_unit": name,
                "site_index_band": str(row[1]).strip(),
                "regen_delay": float(row[2]),
                "oaf1_pct": float(row[3]),
                "oaf2_pct": float(row[4]),
                "method": str(row[5]).strip().lower(),
                "method_percent": float(row[6]),
                "species": [
                    {"code": code, "percent": int(float(pct))}
                    for code, pct in zip(str(row[7]).split(), str(row[8]).split())
                ],
                "density": int(float(str(row[9]).split()[0])),
            }
        )
    if len(rows) != 10:
        raise RuntimeError(f"TSA 30 Table 17 parsed {len(rows)} rows, expected 10")
    return {
        "slug": "tsa-30",
        "source": "fresh-tsa-portal/full-builds/tsa-30/reference/30ts03dp.pdf",
        "table": "Table 17. Regeneration assumptions by analysis unit",
        "page": 18,
        "rows": rows,
        "notes": [
            "Site-index bands and leading species select the row; the model AU's area-weighted VRI site index is passed to TIPSY.",
            "Cedar has two published age-based rows (<100 years, 100+ years) differing only in regeneration delay; the model AU mean stand age selects the row.",
            "Section 6.3.5 applies the 2% average genetic gain to Cedar, Fir and Spruce planted stock.",
            "Alder is planted Fd 75% / Dr 25% at 1200 stems/ha; natural Hemlock/Balsam regeneration is Hw 100% at 1700 stems/ha.",
        ],
    }


def parse_tsa22() -> dict:
    return {
        "slug": "tsa-22",
        "source": "fresh-tsa-portal/data/tsr_reference/tsa-22/22tsra_2022.pdf; fresh-tsa-portal/full-builds/tsa-22/reference/22ts_dp_2017_Dec_22.pdf",
        "table": "TSR 2022 AAC Rationale growth-and-yield/OAF sections; 2017 data package Sections 8.2.3-8.6",
        "pages": [16, 17, 50, 51, 52],
        "defaults": {
            "model": "TIPSY 4.4 / BatchTipsy",
            "oaf1": 0.85,
            "oaf2": 0.95,
            "genetic_worth": 0.0,
            "regen_delay": 1,
            "planting_density": 1200,
            "method": "planted",
            "site_index_source": "provincial site productivity layer (siteprod.tif) at model-universe stand centroids, area-weighted by species band",
        },
        "notes": [
            "TSR 2022 does not publish a per-analysis-unit regeneration table: managed yields come from the FAIB MSYT process using RESULTS species records and the provincial site-productivity layer.",
            "The rebuild applies the published TSR 2022 standard OAFs (OAF1 15% = 0.85, OAF2 5% = 0.95), planted regeneration, the 2017 data package's average regeneration delay (~1 year after one-year-old stock) and 1200 stems/ha planting density; species is the model AU's leading VRI species because RESULTS species records are not in the public package.",
            "The rationale notes Armillaria root rot in ICH/IDF moist warm Douglas-fir-leading stands and says staff estimated OAF2 10%; the 2022 base case used the standard 5% OAF2 and the chief forester accounted for the overestimation in the decision. Residual genetic-worth and RESULTS-composition gaps are recorded in the contract caveats.",
        ],
    }


def sample_siteprod(slug: str) -> pd.DataFrame:
    """Sample provincial site-productivity raster at model-universe centroids."""

    import geopandas as gpd

    code = slug.split("-")[1]
    gpkg = WORKSPACE / f"tsa{code}-tsr-instance" / "output" / f"tsa{code}_model_universe_official.gpkg"
    raster = WORKSPACE / "fresh-tsa-portal" / "full-builds" / slug / "data" / "external" / "bc" / "siteprod" / "siteprod.tif"
    bandmap = json.loads((raster.parent / "siteprod.bandmap.json").read_text(encoding="utf-8"))
    bands = bandmap["bands_1_based"]
    frame = gpd.read_file(
        gpkg,
        columns=["FEATURE_ID", "au_id", "SPECIES_CD_1", "AREA_HA", "THLB_HA", "stratum", "si_level", "SITE_INDEX"],
        engine="pyogrio",
    )
    centroids = frame.geometry.centroid
    xs = centroids.x.to_numpy()
    ys = centroids.y.to_numpy()
    frame = frame.drop(columns="geometry")
    species = frame["SPECIES_CD_1"].fillna("").astype(str).str.upper().str.strip()
    lead = frame["stratum"].fillna("").astype(str).str.split("_").str[-1].str.upper()

    def band_code(row_species: str, row_lead: str) -> str | None:
        for candidate in (row_species, row_lead, row_species[:2], row_lead[:2]):
            if candidate in bands:
                return candidate
        return None

    codes = [band_code(row_species, row_lead) for row_species, row_lead in zip(species, lead)]
    values = np.full(len(frame), np.nan)
    with rasterio.open(raster) as source:
        nodata = source.nodata
        for code_name in sorted({c for c in codes if c}):
            indices = np.where(np.asarray(codes) == code_name)[0]
            coords = list(zip(xs[indices], ys[indices]))
            sampled = np.asarray(
                [row[0] for row in source.sample(coords, indexes=bands[code_name])], dtype=float
            )
            sampled[(sampled <= 0) | (sampled > 60)] = np.nan
            if nodata is not None:
                sampled[sampled == nodata] = np.nan
            values[indices] = sampled
    frame["SITEPROD_SI"] = values
    frame["AREA_HA"] = pd.to_numeric(frame["AREA_HA"], errors="coerce").fillna(0.0)
    frame["THLB_HA"] = pd.to_numeric(frame["THLB_HA"], errors="coerce").fillna(0.0)
    rows = []
    for au_id, group in frame.groupby("au_id"):
        ok = group["SITEPROD_SI"].notna() & (group["AREA_HA"] > 0)
        mean = (
            float(np.average(group.loc[ok, "SITEPROD_SI"], weights=group.loc[ok, "AREA_HA"]))
            if ok.any()
            else float("nan")
        )
        rows.append(
            {
                "au_id": int(au_id),
                "siteprod_si": round(mean, 2) if np.isfinite(mean) else "",
                "area_ha": round(float(group["AREA_HA"].sum()), 1),
                "valid_area_ha": round(float(group.loc[ok, "AREA_HA"].sum()), 1),
            }
        )
    return pd.DataFrame(rows).sort_values("au_id")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--siteprod", action="store_true", help="also resample TSA 22/25 site-productivity rasters")
    args = parser.parse_args()
    _write("tsa-02_table21.json", parse_tsa02())
    _write("tsa-04_table29.json", parse_tsa04())
    _write("tsa-17_appendix_a.json", parse_tsa17())
    _write("tsa-25_table19.json", parse_tsa25())
    _write("tsa-30_table17.json", parse_tsa30())
    _write("tsa-22_documented_defaults.json", parse_tsa22())
    if args.siteprod:
        for slug in ("tsa-22", "tsa-25"):
            table = sample_siteprod(slug)
            path = OUT / f"{slug}_siteprod_au_si.csv"
            table.to_csv(path, index=False)
            print(f"wrote data/tsr_regeneration_assumptions/{path.name} ({len(table)} AUs)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
