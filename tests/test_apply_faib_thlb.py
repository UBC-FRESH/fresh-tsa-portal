"""The THLB overlay allocates the layer's own area and keeps the stand identity."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import geopandas as gpd
import numpy as np
import pytest
from shapely.geometry import box

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "apply_faib_thlb.py"
spec = importlib.util.spec_from_file_location("apply_faib_thlb", SCRIPT)
assert spec is not None and spec.loader is not None
apply_faib_thlb = importlib.util.module_from_spec(spec)
spec.loader.exec_module(apply_faib_thlb)


def _fragments() -> gpd.GeoDataFrame:
    """Return two stands with a fragment id."""

    return gpd.GeoDataFrame(
        {"AREA_HA": [100.0, 100.0], "FRAGMENT_I": [1, 2]},
        geometry=[box(0, 0, 1000, 1000), box(1000, 0, 2000, 1000)],
        crs="EPSG:3005",
    )


def test_the_split_writes_one_managed_and_one_unmanaged_row_per_stand() -> None:
    """The managed rows carry the THLB and the unmanaged rows the rest of the AFLB."""

    result = apply_faib_thlb._split(
        _fragments(), np.array([100.0, 100.0]), np.array([50.0, 25.0])
    )

    managed = result[result["IFM"] == "managed"]
    unmanaged = result[result["IFM"] == "unmanaged"]
    assert managed["AREA_HA"].sum() == 75.0
    assert unmanaged["AREA_HA"].sum() == 125.0
    assert result["AREA_HA"].sum() == 200.0
    assert managed["RETENTION"].eq(0.0).all()
    assert unmanaged["RETENTION"].eq(1.0).all()


def test_the_split_keeps_the_source_stand_and_gives_each_row_a_block() -> None:
    """A block can be traced to the stand it came from."""

    result = apply_faib_thlb._split(
        _fragments(), np.array([100.0, 100.0]), np.array([50.0, 25.0])
    )
    assert set(result["SOURCE_FRAGMENT"]) == {1, 2}
    assert result["BLOCK"].is_unique
    assert "FRAGMENT_I" not in result.columns


def test_fragments_without_an_id_are_refused() -> None:
    """The overlay refuses to renumber stands it cannot trace."""

    fragments = gpd.GeoDataFrame(
        {"AREA_HA": [100.0]},
        geometry=[box(0, 0, 1000, 1000)],
        crs="EPSG:3005",
    )
    with pytest.raises(SystemExit):
        apply_faib_thlb._source_ids(fragments)
