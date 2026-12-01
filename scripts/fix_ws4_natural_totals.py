#!/usr/bin/env python3
"""Replace managed-total curves on natural-origin tracks with the natural curve.

The pre-fix FEMIC Patchworks exporter wrote the future managed total curve into
``feature.Yield.managed.Total`` for natural-origin stands. The species curves on
the same select were natural, so the total was inconsistent with the species sum.
This module repairs an already-compiled WS4 dataset in place:

* map each AU to its natural total curve from the unmanaged-natural tracks;
* replace ``feature.Yield.managed.Total`` on every natural-origin managed track;
* write a data-quality sidecar recording the correction;
* leave planted/post-harvest tracks on their managed curves.
"""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

import pandas as pd


def repair_dataset(dataset: Path) -> dict[str, int]:
    features_path = dataset / "features.parquet"
    tracks_path = dataset / "tracks.parquet"
    features = pd.read_parquet(features_path)
    tracks = pd.read_parquet(tracks_path)
    tracks = tracks.copy()
    tracks["origin"] = tracks["name"].str.extract(r"ORIGIN\(([^)]+)\)")
    tracks["ifm"] = tracks["name"].str.extract(r"IFM\(([^)]+)\)")
    tracks["au"] = tracks["name"].str.extract(r"AU\(([^)]+)\)")

    natural_unmanaged = (
        features[features["label"] == "feature.Yield.unmanaged.Total"]
        .merge(tracks[["track_id", "origin", "ifm", "au"]], on="track_id")
        .loc[lambda frame: (frame["origin"] == "natural") & (frame["ifm"] == "unmanaged")]
    )
    au_curve = (
        natural_unmanaged.groupby("au")["curve_id"].agg(lambda values: int(values.iloc[0]))
    ).to_dict()

    natural_managed = (
        features[features["label"] == "feature.Yield.managed.Total"]
        .merge(tracks[["track_id", "origin", "ifm", "au"]], on="track_id")
        .loc[lambda frame: (frame["origin"] == "natural") & (frame["ifm"] == "managed")]
    )
    natural_managed = natural_managed.assign(
        natural_curve=natural_managed["au"].map(au_curve)
    )
    replace = natural_managed.loc[
        natural_managed["natural_curve"].notna()
        & (natural_managed["curve_id"] != natural_managed["natural_curve"])
    ]
    if replace.empty:
        return {"tracks_repaired": 0, "already_natural": int(len(natural_managed))}

    backup = features_path.with_suffix(".pre_natural_fix.parquet")
    if not backup.exists():
        shutil.copy2(features_path, backup)
    features.loc[replace.index, "curve_id"] = replace["natural_curve"].astype(int)
    features.to_parquet(features_path, index=False)

    sidecar = dataset / "data_quality.yaml"
    payload = {
        "status": "corrected",
        "corrections": [
            {
                "id": "natural_origin_total_curve",
                "description": (
                    "feature.Yield.managed.Total on natural-origin managed tracks "
                    "now uses the untreated/natural total curve for the same AU."
                ),
                "tracks_repaired": int(len(replace)),
            }
        ],
    }
    sidecar.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    return {
        "tracks_repaired": int(len(replace)),
        "already_natural": int(len(natural_managed) - len(replace)),
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("datasets", nargs="+", type=Path)
    args = parser.parse_args()
    for dataset in args.datasets:
        result = repair_dataset(dataset)
        print(f"{dataset}: {result}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
