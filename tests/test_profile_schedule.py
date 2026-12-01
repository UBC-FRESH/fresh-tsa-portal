from __future__ import annotations

import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "build_profile_schedule.py"
spec = importlib.util.spec_from_file_location("build_profile_schedule", SCRIPT)
assert spec is not None and spec.loader is not None
seed = importlib.util.module_from_spec(spec)
spec.loader.exec_module(seed)


def _write_dataset(root: Path) -> None:
    curves = pd.DataFrame(
        [
            {"curve_id": 1, "x": age, "y": 100.0}
            for age in range(201)
        ]
        + [
            {"curve_id": 2, "x": age, "y": 200.0}
            for age in range(201)
        ]
    )
    curves.to_parquet(root / "curves.parquet", index=False)
    pd.DataFrame(
        [
            {
                "block_id": 1,
                "track_id": 1,
                "offset": 100,
                "area_ha": 10.0,
            }
        ]
    ).to_parquet(root / "blocks.parquet", index=False)
    pd.DataFrame(
        [
            {"track_id": 1, "name": "AU(1)+IFM(managed)+ORIGIN(natural)"},
            {"track_id": 2, "name": "AU(1)+IFM(managed)+ORIGIN(planted)"},
        ]
    ).to_parquet(root / "tracks.parquet", index=False)
    pd.DataFrame(
        [
            {"track_id": 1, "label": "feature.Yield.managed.Total", "curve_id": 1},
            {"track_id": 2, "label": "feature.Yield.managed.Total", "curve_id": 2},
        ]
    ).to_parquet(root / "features.parquet", index=False)
    pd.DataFrame(
        [
            {
                "track_id": 1,
                "begin": 60,
                "end": 1000,
                "treatment": "CC",
                "new_track": 2,
                "offset": 0,
                "retain": 0.0,
            }
        ]
    ).to_parquet(root / "treatments.parquet", index=False)
    pd.DataFrame(
        [
            {
                "track_id": 1,
                "treatment": "CC",
                "label": "product.HarvestedVolume.managed.Total.CC",
                "curve_id": 1,
            },
            {
                "track_id": 2,
                "treatment": "CC",
                "label": "product.HarvestedVolume.managed.Total.CC",
                "curve_id": 2,
            },
        ]
    ).to_parquet(root / "products.parquet", index=False)


def test_seed_follows_cc_transition_to_planted_curve(tmp_path: Path) -> None:
    _write_dataset(tmp_path)
    state = seed._managed_state(tmp_path)
    assert state["transition"][1] == 2
    assert state["lookup"][1, 100] == 100.0
    assert state["lookup"][2, 10] == 200.0

    schedule, achieved, _ = seed._run(state, [1000.0, 1000.0], 100, max_overshoot=0.05)
    assert schedule[0]["block_id"] == 1
    assert achieved[0] == 1000.0
    # The second rotation is valued on track 2 (200 m3/ha), not track 1 (100).
    assert achieved[1] == 2000.0


def test_choose_blocks_avoids_single_block_overshoot() -> None:
    volumes = np.array([1000.0, 10.0, 10.0])
    chosen, total = seed._choose_blocks(
        volumes, np.array([0, 1, 2]), target=15.0, max_overshoot=0.05
    )
    assert 0 not in chosen
    assert total <= 25.0


def test_product_curve_preferred_over_feature_curve(tmp_path: Path) -> None:
    _write_dataset(tmp_path)
    features = pd.read_parquet(tmp_path / "features.parquet")
    features.loc[features["track_id"] == 1, "curve_id"] = 2
    features.to_parquet(tmp_path / "features.parquet", index=False)
    state = seed._managed_state(tmp_path)
    # The product curve for track 1 is curve 1 (100), not the feature curve 2.
    assert state["lookup"][1, 100] == 100.0
