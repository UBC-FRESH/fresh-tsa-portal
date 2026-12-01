from __future__ import annotations

import importlib.util
from pathlib import Path

import geopandas as gpd
import numpy as np
from shapely.geometry import box

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "apply_faib_thlb.py"
spec = importlib.util.spec_from_file_location("apply_faib_thlb", SCRIPT)
assert spec is not None and spec.loader is not None
apply_faib_thlb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(apply_faib_thlb)


def test_split_encodes_retention_per_row_without_double_counting() -> None:
    fragments = gpd.GeoDataFrame(
        {"AREA_HA": [100.0, 100.0]},
        geometry=[box(0, 0, 1000, 1000), box(1000, 0, 2000, 1000)],
        crs="EPSG:3005",
    )

    result, summary = apply_faib_thlb._split(
        fragments,
        np.array([1.0, 1.0]),
        np.array([0.5, 0.25]),
        target_aflb_ha=200.0,
        target_thlb_ha=75.0,
    )

    managed = result[result["IFM"] == "managed"]
    unmanaged = result[result["IFM"] == "unmanaged"]
    assert summary["aflb_scale"] == 1.0
    assert summary["thlb_scale"] == 1.0
    assert managed["RETENTION"].eq(0.0).all()
    assert unmanaged["RETENTION"].eq(1.0).all()
    assert managed["AREA_HA"].sum() == 75.0
    assert unmanaged["AREA_HA"].sum() == 125.0
    assert result["AREA_HA"].sum() == 200.0
