#!/usr/bin/env python3
"""Audit TSA model quality against the TSA 07 reference standard.

This is deliberately separate from base-case feasibility. A model can meet a
minimum-only harvest profile and still be a poor TSR reproduction if it lacks
the young cohort, uses bridge curves, or is scaled to the published landbase.

The TSA 07 reference standard is:

- true BatchTIPSY (BTC) curves with TSR OAFs and genetic gains;
- TSR existing-managed 500-series AUs;
- restored VRI age 1-29 managed cohort;
- official FAIB THLB overlay;
- even-flow and TSR stock-floor objectives.

Outputs ``data/model_quality_audit.csv`` and ``.md``.
"""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
PORTAL = ROOT / "fresh-tsa-portal"
INSTANCES = ROOT / "tsa-instances-consistent"
AUDIT = PORTAL / "data" / "tsr" / "instance_provenance_audit.csv"
RELEASE = PORTAL / "releases" / "bc-scale-v1.1" / "release_manifest.json"


def main() -> int:
    audit = pd.read_csv(AUDIT)
    validated = audit[audit["base_case_status"] == "validated"].sort_values("tsa_code")
    release_rows = {}
    if RELEASE.is_file():
        release_rows = {
            row["slug"]: row
            for row in json.loads(RELEASE.read_text(encoding="utf-8"))["instances"]
        }
    rows = []
    for _, row in validated.iterrows():
        slug = str(row["slug"])
        root = INSTANCES / slug
        instance = json.loads((root / "instance.json").read_text(encoding="utf-8"))
        blocks = pd.read_parquet(root / "ws4/build/compiled-reconstructed/blocks.parquet")
        tracks = pd.read_parquet(root / "ws4/build/compiled-reconstructed/tracks.parquet")
        managed = set(
            tracks[tracks["name"].str.contains("IFM(managed)", regex=False)]["track_id"].astype(int)
        )
        managed_blocks = blocks[blocks["track_id"].isin(managed)]
        area = float(managed_blocks["area_ha"].sum())
        young = float(managed_blocks.loc[managed_blocks["offset"] < 30, "area_ha"].sum())
        median_age = float(managed_blocks["offset"].median()) if len(managed_blocks) else None
        curve_type = str(instance.get("curve_source", {}).get("type", ""))
        land_base = instance.get("reconstructed_land_base", {})
        release = release_rows.get(slug, {})
        stock = release.get("initial_managed_stock_m3")
        stock_per_ha = (float(stock) / area) if stock and area else None
        mean = release.get("base_case_m3_per_year")
        aac = float(instance.get("aac_m3") or 0)
        ratio = (float(mean) / aac) if mean and aac else None

        flags: list[str] = []
        if curve_type == "true_batch_tipsy":
            tier = "tsr_faithful"
        elif curve_type == "vdyp7_tipsy_existing_managed":
            tier = "existing_managed"
        else:
            tier = "bridge_curves"
            flags.append("bridge_curves_not_btc")
        if area and young / area < 0.01:
            flags.append("missing_young_cohort")
        if land_base.get("method", "").startswith("stand_level_official_thlb_overlay"):
            pass
        elif "calibrated" in str(land_base.get("method", "")):
            flags.append("calibrated_landbase")
        scale = land_base.get("thlb_scale")
        if isinstance(scale, (int, float)) and float(scale) > 1.2:
            flags.append("thlb_scaled_gt_1.2")
        if stock_per_ha is not None and not 100 <= stock_per_ha <= 400:
            flags.append("stock_per_ha_outlier")
        if ratio is not None and (ratio > 1.25 or ratio < 0.8):
            flags.append("profile_aac_ratio_outlier")
        rows.append(
            {
                "slug": slug,
                "tsa_code": str(row["tsa_code"]).zfill(2),
                "tsa_name": row["tsa_name"],
                "curve_type": curve_type,
                "quality_tier": tier,
                "landbase_method": land_base.get("method"),
                "managed_ha": round(area, 1),
                "median_age": median_age,
                "young_pct": round(100 * young / area, 2) if area else 0.0,
                "initial_stock_m3": stock,
                "stock_per_ha": round(stock_per_ha, 1) if stock_per_ha else None,
                "base_case_mean_m3": mean,
                "aac_m3": aac,
                "profile_aac_ratio": round(ratio, 3) if ratio else None,
                "flags": ";".join(flags),
            }
        )
    frame = pd.DataFrame(rows)
    frame.to_csv(PORTAL / "data" / "model_quality_audit.csv", index=False)
    lines = [
        "# TSA model quality audit",
        "",
        "Separate from base-case feasibility. The reference standard is TSA 07:",
        "true BTC curves, TSR existing-managed AUs, restored age 1-29 cohort, and",
        "official FAIB THLB.",
        "",
        "## Counts",
        "",
        "| Tier | TSAs |",
        "|---|---:|",
    ]
    counts = frame["quality_tier"].value_counts()
    for tier, count in counts.items():
        lines.append(f"| {tier} | {int(count)} |")
    lines.extend(
        [
            "",
            "## Instances",
            "",
            "| TSA | Name | Tier | Young % | Median age | Stock m3/ha | Profile/AAC | Flags |",
            "|---|---|---|---:|---:|---:|---:|---|",
        ]
    )
    for _, row in frame.iterrows():
        lines.append(
            f"| {row['tsa_code']} | {row['tsa_name']} | {row['quality_tier']} | "
            f"{row['young_pct']:.1f} | {row['median_age']:.0f} | "
            f"{row['stock_per_ha'] if row['stock_per_ha'] is not None else 'n/a'} | "
            f"{row['profile_aac_ratio'] if row['profile_aac_ratio'] is not None else 'n/a'} | "
            f"{row['flags']} |"
        )
    (PORTAL / "data" / "model_quality_audit.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(frame.to_string(index=False))
    print(json.dumps({"tiers": counts.to_dict(), "instances": len(frame)}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
