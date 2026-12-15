#!/usr/bin/env python3
"""Prepare the TSA 07 existing-managed (500-series) AU bundle and VRI checkpoint.

The Golden TSA TSR defines 45,803 ha of THLB as existing managed stands.  Those stands
start on the published 500-series yield curves (Appendix C) and move to future managed
curves after harvest.  The generic FEMIC bundle only carries the natural (100-series)
and future managed (200-series) AUs, so this script adds the seven conifer 500-series
AUs and reassigns the age<=60 planted VRI polygons to them.

Outputs, relative to the instance root:

* ``data/model_input_bundle_em``
* ``data/vri_vclr1p_checkpoint7_em.feather``
"""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

import pandas as pd

# New AU id, stratum label, CANFI species, TSR 500-series AU, species codes.
EM_AUS = (
    (715001, "EM_FD_DRY", 500, "501"),
    (715002, "EM_FD_WET", 500, "502"),
    (715003, "EM_CW", 301, "503"),
    (715004, "EM_HW", 402, "504"),
    (715005, "EM_BS", 104, "505"),
    (715006, "EM_SX", 100, "506"),
    (715007, "EM_PLI", 204, "507"),
)


def build_bundle(source: Path, target: Path, appendix_c: Path) -> pd.DataFrame:
    if target.exists():
        shutil.rmtree(target)
    shutil.copytree(source, target)

    au = pd.read_csv(target / "au_table.csv")
    curve_table = pd.read_csv(target / "curve_table.csv")
    points = pd.read_csv(target / "curve_points_table.csv")
    tsr = pd.read_csv(appendix_c)
    tsr = tsr[pd.to_numeric(tsr["au"], errors="coerce") < 600].copy()

    new_aus = []
    new_curve_rows = []
    new_point_rows = []
    for au_id, stratum, canfi, tsr_au in EM_AUS:
        new_aus.append(
            {
                "Unnamed: 0": len(au) + len(new_aus),
                "au_id": au_id,
                "tsa": 7,
                "stratum_code": stratum,
                "si_level": "M",
                "canfi_species": canfi,
                "source_local_au_id": 15000 + int(tsr_au),
                "source_managed_local_au_id": 21500 + int(tsr_au),
                "source_unmanaged_local_au_id": 15000 + int(tsr_au),
                "untreated_curve_id": au_id,
                "treated_curve_id": au_id,
                "unmanaged_curve_id": au_id,
                "managed_curve_id": au_id,
            }
        )
        new_curve_rows.append(
            {
                "Unnamed: 0": len(curve_table) + len(new_curve_rows),
                "curve_id": au_id,
                "curve_type": "untreated",
            }
        )
        for row in tsr[tsr["au"] == int(tsr_au)].sort_values("age").itertuples(index=False):
            new_point_rows.append(
                {
                    "Unnamed: 0": len(points) + len(new_point_rows),
                    "curve_id": au_id,
                    "x": int(row.age),
                    "y": float(row.volume),
                }
            )

    au = pd.concat([au, pd.DataFrame(new_aus)], ignore_index=True)
    curve_table = pd.concat([curve_table, pd.DataFrame(new_curve_rows)], ignore_index=True)
    points = pd.concat([points, pd.DataFrame(new_point_rows)], ignore_index=True)
    au.to_csv(target / "au_table.csv", index=False)
    curve_table.to_csv(target / "curve_table.csv", index=False)
    points.to_csv(target / "curve_points_table.csv", index=False)
    return au


def build_checkpoint(source: Path, target: Path) -> tuple[pd.DataFrame, int]:
    frame = pd.read_feather(source)
    area = pd.to_numeric(frame["POLYGON_AREA"], errors="coerce")
    shape_area = pd.to_numeric(frame["Shape_Area"], errors="coerce") / 10_000.0
    age = pd.to_numeric(frame["PROJ_AGE_1"], errors="coerce")
    thlb = pd.to_numeric(frame["thlb_raw"], errors="coerce").fillna(0.0)
    eligible = (age <= 60) & (thlb > 0)
    species = frame["SPECIES_CD_1"].astype(str).str.upper()
    bec = frame["BEC_ZONE_CODE"].astype(str).str.upper()

    new_au = pd.Series(pd.NA, index=frame.index, dtype="Int64")
    new_au[eligible & species.isin(["FDI", "FD"]) & (bec == "ICH")] = 715002
    new_au[eligible & species.isin(["FDI", "FD"]) & (bec != "ICH")] = 715001
    new_au[eligible & species.isin(["CW", "PW"])] = 715003
    new_au[eligible & (species == "HW")] = 715004
    new_au[eligible & species.isin(["BL", "SE", "PL", "LW"])] = 715005
    new_au[eligible & species.isin(["SX", "SW"])] = 715006
    new_au[eligible & (species == "PLI")] = 715007

    frame["au"] = new_au.fillna(frame["au"]).astype(frame["au"].dtype)
    imputed = int(new_au.notna().sum())
    frame.loc[new_au.notna(), "si_level"] = "M"
    for au_id, stratum, _canfi, _tsr_au in EM_AUS:
        frame.loc[new_au == au_id, "stratum"] = stratum
    frame.to_feather(target)
    return frame, imputed


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--instance-root", type=Path, required=True)
    parser.add_argument("--bundle", default="data/model_input_bundle")
    parser.add_argument("--bundle-out", default="data/model_input_bundle_em")
    parser.add_argument("--checkpoint", default="data/vri_vclr1p_checkpoint7.feather")
    parser.add_argument("--checkpoint-out", default="data/vri_vclr1p_checkpoint7_em.feather")
    parser.add_argument("--appendix-c", default="data/tsr_appendix_c_curves.csv")
    args = parser.parse_args()

    root = args.instance_root.resolve()
    # the appendix is a source input that lives in the portal, not in the lane:
    # a lane is rebuilt from scratch and would lose it
    au = build_bundle(root / args.bundle, root / args.bundle_out, args.appendix_c)
    frame, imputed = build_checkpoint(root / args.checkpoint, root / args.checkpoint_out)
    summary = {
        "analysis_units": int(len(au)),
        "stands": int(len(frame)),
        "imputed_si_level": {
            "value": "M",
            "features": imputed,
            "reason": "a stand moved to an existing-managed analysis unit has no "
            "site-index level of its own",
        },
        "bundle": str(root / args.bundle_out),
        "checkpoint": str(root / args.checkpoint_out),
    }
    (root / args.checkpoint_out).with_suffix(".summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    print(json.dumps(summary, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
