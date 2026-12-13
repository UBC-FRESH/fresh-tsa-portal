from __future__ import annotations

import json
import os
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
INSTANCES = Path(
    os.environ.get("TSA_INSTANCES_ROOT", ROOT.parent / "tsa-instances-consistent")
)

# The consistent instance bundle is a sibling data repository, not part of this
# one. A checkout without it has nothing to scan, so the module skips instead of
# reporting an empty bundle as a failure.
pytestmark = pytest.mark.skipif(
    not INSTANCES.is_dir(),
    reason=f"consistent instance bundle not available at {INSTANCES}",
)


def _datasets() -> list[Path]:
    """Every compiled dataset in the consistent instance bundle."""
    return sorted(
        manifest.parent
        for manifest in INSTANCES.glob("tsa-*/ws4/build/*/manifest.json")
        if (manifest.parent / "curves.parquet").is_file()
    )


DATASETS = _datasets()


def test_the_bundle_has_compiled_datasets() -> None:
    """The scan is only meaningful when it actually finds datasets."""
    assert len(DATASETS) >= 37


@pytest.mark.parametrize("dataset", DATASETS, ids=lambda path: str(path.parent.name) + "/" + path.name)
def test_no_compiled_curve_point_is_non_finite(dataset: Path) -> None:
    """A track with no yield curve prices as met and simulates as NaN.

    A TSR bundle integration once overwrote treated curves with the yield
    model's empty rows; this fails if any compiled dataset carries one again.
    """
    curves = pd.read_parquet(dataset / "curves.parquet")
    values = curves["y"].to_numpy(dtype=float)
    broken = sorted(curves.loc[~np.isfinite(values), "curve_id"].unique())
    assert not broken, f"{dataset} has non-finite curve points: {broken[:10]}"


def test_published_managed_yield_curves_are_usable() -> None:
    """Every published dataset's managed yield curves carry a real yield.

    A deciduous analysis unit used to be integrated from the coniferous volume
    column alone, which compiled an all-zero curve; a rejected species code
    compiled a one-point curve. Either makes a track harvest nothing.
    """
    problems: list[str] = []
    for path in sorted(INSTANCES.glob("tsa-*/instance.json")):
        instance = json.loads(path.read_text(encoding="utf-8"))
        dataset = path.parent / str((instance.get("ws4") or {}).get("dataset") or "")
        if not (dataset / "curves.parquet").is_file():
            problems.append(f"{path.parent.name}: no compiled dataset")
            continue
        curves = pd.read_parquet(dataset / "curves.parquet")
        features = pd.read_parquet(dataset / "features.parquet")
        managed = set(
            features.loc[features["label"] == "feature.Yield.managed.Total", "curve_id"].astype(int)
        )
        subset = curves[curves["curve_id"].isin(managed)]
        zero = subset.groupby("curve_id")["y"].agg(lambda values: bool((values.fillna(0) <= 0).all()))
        short = subset.groupby("curve_id").size() < 3
        if zero.any():
            problems.append(f"{path.parent.name}: all-zero curves {sorted(zero[zero].index)[:5]}")
        if short.any():
            problems.append(f"{path.parent.name}: short curves {sorted(short[short].index)[:5]}")
    assert not problems, "; ".join(problems)


def test_the_published_dataset_of_every_instance_is_scanned() -> None:
    """Each instance's published dataset is one of the datasets under test."""
    published = set()
    for path in INSTANCES.glob("tsa-*/instance.json"):
        instance = json.loads(path.read_text(encoding="utf-8"))
        relative = str((instance.get("ws4") or {}).get("dataset") or "")
        if relative:
            published.add((path.parent / relative).resolve())
    assert published
    assert published <= set(DATASETS)
