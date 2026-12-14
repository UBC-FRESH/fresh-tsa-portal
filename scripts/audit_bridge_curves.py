#!/usr/bin/env python3
"""Audit the bridge-curve models for the two systemic defects.

1. The legacy checkpoint filter drops VRI age 1-29 stands. Those are recent
   harvests/fires; recent harvests are legally planted and belong in the managed
   existing cohort.
2. The TIPSY bridge can emit physically impossible yield curves (the known
   3,488 m3/ha Cw curve). Report how many curves and how much area are affected.
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
PORTAL = ROOT / "fresh-tsa-portal"
INSTANCES = ROOT / "tsa-instances-consistent"
AUDIT = PORTAL / "data" / "tsr" / "instance_provenance_audit.csv"


def checkpoint_young(path: Path) -> tuple[int, float, float, int]:
    frame = pd.read_feather(path)
    age = pd.to_numeric(frame.get("PROJ_AGE_1"), errors="coerce")
    area = pd.to_numeric(frame.get("POLYGON_AREA"), errors="coerce")
    if area.isna().all():
        area = pd.to_numeric(frame.get("FEATURE_AREA_SQM"), errors="coerce") / 1e4
    young = age < 30
    return (
        int(young.sum()),
        round(float(area[young].sum()), 1),
        round(float(area.sum()), 1),
        len(frame),
    )


def curve_audit(dataset: Path) -> dict:
    blocks = pd.read_parquet(dataset / "blocks.parquet")
    tracks = pd.read_parquet(dataset / "tracks.parquet")
    features = pd.read_parquet(dataset / "features.parquet")
    curves = pd.read_parquet(dataset / "curves.parquet")
    managed = set(
        tracks[tracks["name"].str.contains("IFM(managed)", regex=False)]["track_id"].astype(int)
    )
    blocks = blocks[blocks["track_id"].isin(managed)]
    yield_rows = features[features["label"] == "feature.Yield.managed.Total"][
        ["track_id", "curve_id"]
    ].drop_duplicates("track_id")
    merged = blocks.merge(yield_rows, on="track_id", how="left")
    by_curve = {cid: g.sort_values("x")[["x", "y"]].to_numpy() for cid, g in curves.groupby("curve_id")}
    rows = []
    for cid, group in merged.groupby("curve_id"):
        points = by_curve.get(cid)
        if points is None:
            continue
        x, y = points[:, 0], points[:, 1]
        rows.append(
            {
                "curve_id": cid,
                "area_ha": float(group["area_ha"].sum()),
                "y100": float(np.interp(100, x, y)),
                "y200": float(np.interp(200, x, y)),
                "ymax": float(y.max()),
            }
        )
    frame = pd.DataFrame(rows)
    if frame.empty:
        return {"curves": 0, "absurd_area_pct": 0.0, "absurd_curves": 0, "max_y200": None}
    absurd = frame[(frame["y100"] > 600) | (frame["ymax"] > 1200)]
    total_area = float(frame["area_ha"].sum())
    return {
        "curves": len(frame),
        "absurd_curves": len(absurd),
        "absurd_area_pct": round(100 * float(absurd["area_ha"].sum()) / total_area, 3)
        if total_area
        else 0.0,
        "max_y200": round(float(frame["y200"].max()), 1),
    }


def main() -> int:
    audit = pd.read_csv(AUDIT)
    validated = audit[audit["base_case_status"] != "screening_only"].sort_values("tsa_code")
    rows = []
    for _, row in validated.iterrows():
        slug = str(row["slug"])
        tsa = str(row["tsa_code"]).zfill(2)
        build = PORTAL / "full-builds" / slug / "data"
        cp1 = build / "vri_vclr1p_checkpoint1.feather"
        cp2 = build / "vri_vclr1p_checkpoint2.feather"
        young1 = checkpoint_young(cp1) if cp1.is_file() else None
        young2 = checkpoint_young(cp2) if cp2.is_file() else None
        curves = curve_audit(INSTANCES / slug / "ws4/build/compiled-reconstructed")
        rows.append(
            {
                "slug": slug,
                "tsa_code": tsa,
                "tsa_name": row["tsa_name"],
                "cp1_young_polys": young1[0] if young1 else None,
                "cp1_young_ha": young1[1] if young1 else None,
                "cp1_total_ha": young1[2] if young1 else None,
                "cp2_young_polys": young2[0] if young2 else None,
                "cp2_young_ha": young2[1] if young2 else None,
                "young_dropped_ha": round(young1[1] - young2[1], 1) if young1 and young2 else None,
                "absurd_curves": curves["absurd_curves"],
                "absurd_area_pct": curves["absurd_area_pct"],
                "max_y200": curves["max_y200"],
            }
        )
    frame = pd.DataFrame(rows)
    frame.to_csv(PORTAL / "data" / "bridge_curve_audit.csv", index=False)
    lines = [
        "# Bridge-curve and young-cohort audit",
        "",
        "The legacy checkpoint filter keeps `PROJ_AGE_1 >= 30`, dropping recent",
        "harvests/fires. Recent harvests are legally planted and belong in the managed",
        "existing cohort. The TIPSY bridge can also emit impossible yield curves.",
        "",
        "| TSA | Name | Checkpoint1 age<30 ha | Checkpoint2 age<30 ha | Dropped ha | Absurd curves | Absurd area % | Max y200 |",
        "|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for _, row in frame.iterrows():
        lines.append(
            f"| {row['tsa_code']} | {row['tsa_name']} | "
            f"{row['cp1_young_ha'] if row['cp1_young_ha'] is not None else 'n/a'} | "
            f"{row['cp2_young_ha'] if row['cp2_young_ha'] is not None else 'n/a'} | "
            f"{row['young_dropped_ha'] if row['young_dropped_ha'] is not None else 'n/a'} | "
            f"{row['absurd_curves']} | {row['absurd_area_pct']} | "
            f"{row['max_y200'] if row['max_y200'] is not None else 'n/a'} |"
        )
    total_dropped = frame["young_dropped_ha"].fillna(0).sum()
    lines.extend(
        [
            "",
            f"Total age<30 area dropped across the validated set: **{total_dropped:,.0f} ha**.",
            "",
        ]
    )
    (PORTAL / "data" / "bridge_curve_audit.md").write_text("\n".join(lines), encoding="utf-8")
    print(frame.to_string(index=False))
    print(json.dumps({"total_young_dropped_ha": round(float(total_dropped), 1)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
