#!/usr/bin/env python3
"""Build the provincial TSA supply table for the industrial-licensee scenarios.

Each row is one TSA with:

* the validated base-case AAC (m3/yr);
* the TSA centroid in EPSG:3005;
* the sawlog and pulp shares of the base-case harvest, derived from the
  species product accounts in the validated simulation.

The Great Bear Rainforest North/South AACs are the published 803,000 and
830,500 m3/yr benchmarks from the femic-tsa46/47 instances.  They are the best
public numbers available; the legal determinations are not public.

The output is ``data/supply_chain/portfolio/tsa_supply.csv``.  The shares are a
planning split, not a mill-gate sort table; the block-level TSA 27 pilot carries
the explicit sort and price assumptions.
"""

from __future__ import annotations

import json
from pathlib import Path

import geopandas as gpd
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RELEASE = ROOT / "releases/bc-scale-v1.1/validated_instances.csv"
INSTANCES = ROOT.parent / "tsa-instances-consistent"
FEMIC = ROOT.parent / "femic/external"
OUT = ROOT / "data/supply_chain/portfolio"
HARDWOOD_SPECIES = {
    "AC", "ACB", "ACT", "AT", "E", "EP", "LW", "MB", "OA", "OB", "RA", "VB", "YP"
}
CONIFER_SAWLOG_RECOVERY = 0.70
GBR_AAC = {
    "tsa-46": (803000.0, "femic-tsa46-instance/README.md: B.C. Reg. 328/2016"),
    "tsa-47": (830500.0, "femic-tsa47-instance/README.md: B.C. Reg. 328/2016"),
}


def _centroid(instance: Path) -> tuple[float, float] | None:
    """Return the union centroid of an instance's block geometry.

    Parameters
    ----------
    instance : Path
        Instance directory.

    Returns
    -------
    tuple of float or None
        EPSG:3005 centroid, or None when the geometry is absent.
    """
    path = instance / "ws4/geometry/blocks.geojson"
    if not path.is_file():
        return None
    frame = gpd.read_file(path).to_crs(3005)
    if frame.empty:
        return None
    point = frame.geometry.union_all().centroid
    return float(point.x), float(point.y)


def _product_shares(instance: Path) -> tuple[float, float, str]:
    """Return sawlog and pulp shares from the validated simulation.

    Parameters
    ----------
    instance : Path
        Instance directory.

    Returns
    -------
    tuple of float, float, str
        Sawlog share, pulp share, and the source description.
    """
    try:
        metadata = json.loads((instance / "instance.json").read_text())
        run = instance / metadata["ws4"]["run"]
        values = pd.read_csv(run / "simulation/account_values.csv")
    except (OSError, KeyError, ValueError, FileNotFoundError):
        return 0.70, 0.30, "default 70/30 (no product simulation)"
    species = values[
        values["account"].str.startswith("product.HarvestedVolume.managed.")
        & values["account"].str.endswith(".CC")
    ].copy()
    if species.empty:
        return 0.70, 0.30, "default 70/30 (no species accounts)"
    species["species"] = (
        species["account"]
        .str.removeprefix("product.HarvestedVolume.managed.")
        .str.removesuffix(".CC")
    )
    species = species[species["species"] != "Total"]
    totals = species.groupby("species")["value"].sum()
    total = float(totals.sum())
    if total <= 0.0:
        return 0.70, 0.30, "default 70/30 (zero species volume)"
    conifer = float(totals[~totals.index.isin(HARDWOOD_SPECIES)].sum())
    conifer_share = conifer / total
    sawlog_share = CONIFER_SAWLOG_RECOVERY * conifer_share
    return (
        sawlog_share,
        1.0 - sawlog_share,
        f"species composition x {CONIFER_SAWLOG_RECOVERY:.0%} conifer sawlog recovery",
    )


def main() -> int:
    """Write the TSA supply table.

    Returns
    -------
    int
        Process exit status.
    """
    OUT.mkdir(parents=True, exist_ok=True)
    release = pd.read_csv(RELEASE)
    rows: list[dict[str, object]] = []
    for row in release.itertuples(index=False):
        instance = INSTANCES / row.slug
        centroid = _centroid(instance)
        if centroid is None:
            continue
        sawlog_share, pulp_share, share_source = _product_shares(instance)
        rows.append(
            {
                "tsa": f"{int(row.tsa_code):02d}",
                "slug": row.slug,
                "name": row.tsa_name,
                "aac_m3_per_year": float(row.aac_m3_per_year),
                "thlb_ha": float(row.thlb_ha),
                "x": centroid[0],
                "y": centroid[1],
                "sawlog_share": sawlog_share,
                "pulp_share": pulp_share,
                "share_source": share_source,
                "aac_source": "fresh-tsa-portal release bc-scale-v1.1",
            }
        )
    for slug, (aac, source) in GBR_AAC.items():
        repo = FEMIC / f"femic-tsa{slug.removeprefix('tsa-')}-instance"
        aoi = repo / "data/source/aoi"
        candidates = sorted(aoi.glob("*.gpkg")) if aoi.is_dir() else []
        if candidates:
            frame = gpd.read_file(candidates[0]).to_crs(3005)
            point = frame.geometry.union_all().centroid
            x, y = float(point.x), float(point.y)
        else:
            x = y = float("nan")
        rows.append(
            {
                "tsa": slug.removeprefix("tsa-"),
                "slug": slug,
                "name": "Great Bear Rainforest North" if slug.endswith("46") else "Great Bear Rainforest South",
                "aac_m3_per_year": aac,
                "thlb_ha": float("nan"),
                "x": x,
                "y": y,
                "sawlog_share": 0.70,
                "pulp_share": 0.30,
                "share_source": "default 70/30 (GBR product matrix not reduced)",
                "aac_source": source,
            }
        )
    frame = pd.DataFrame(rows)
    frame["tsa"] = frame["tsa"].astype(str)
    frame = frame.sort_values("tsa")
    frame.to_csv(OUT / "tsa_supply.csv", index=False)
    summary = {
        "schema": "fresh.supply_chain.portfolio_supply.v1",
        "tsas": int(len(frame)),
        "aac_m3_per_year": round(float(frame["aac_m3_per_year"].sum()), 1),
        "sawlog_m3_per_year": round(
            float((frame["aac_m3_per_year"] * frame["sawlog_share"]).sum()), 1
        ),
        "pulp_m3_per_year": round(
            float((frame["aac_m3_per_year"] * frame["pulp_share"]).sum()), 1
        ),
        "realized_50pct_m3_per_year": round(
            float(frame["aac_m3_per_year"].sum()) * 0.5, 1
        ),
        "planning_aac_m3_per_year": 45000000.0,
        "realized_50pct_planning_m3_per_year": 22500000.0,
        "gbr_note": "TSA 46/47 use the published 803,000 and 830,500 m3/yr benchmarks; legal determinations are not public.",
    }
    (OUT / "tsa_supply_summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
