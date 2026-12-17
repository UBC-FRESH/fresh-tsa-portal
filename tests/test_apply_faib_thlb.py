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


def _layer_inside_one_stand() -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """Return the allocation for a layer that covers the first stand only."""

    return (
        np.array([100.0, 0.0]),  # the layer's AFLB per stand
        np.array([50.0, 0.0]),  # the layer's THLB per stand
        np.array([100.0, 0.0]),  # the stand area inside the layer
    )


def test_the_calibrated_overlay_carries_the_difference_outside_the_layer() -> None:
    """A published THLB above the layer's is carried by the area outside the layer."""

    aflb, thlb, inside = _layer_inside_one_stand()
    land_base, calibrated_thlb, factors = apply_faib_thlb._calibrate(
        _fragments(), aflb, thlb, inside, target_aflb=200.0, target_thlb=100.0
    )

    assert land_base.tolist() == [100.0, 100.0]
    assert calibrated_thlb.tolist() == [50.0, 50.0]
    assert factors["stand_area_ha"] == 200.0
    assert factors["aflb_scale"] == 1.0
    assert factors["residual_thlb_ha"] == 50.0
    assert factors["outside_thlb_fraction"] == 0.5


def test_the_calibrated_overlay_scales_the_layer_down_to_the_published_thlb() -> None:
    """A published THLB below the layer's scales the layer's pattern down to it."""

    aflb, thlb, inside = _layer_inside_one_stand()
    _land_base, calibrated_thlb, factors = apply_faib_thlb._calibrate(
        _fragments(), aflb, thlb, inside, target_aflb=200.0, target_thlb=25.0
    )

    assert calibrated_thlb.tolist() == [25.0, 0.0]
    assert factors["thlb_scale"] == 0.5


def test_the_calibrated_overlay_scales_the_land_base_down_to_the_published_aflb() -> None:
    """A published AFLB below the stands scales the land base down to it."""

    aflb, thlb, inside = _layer_inside_one_stand()
    land_base, _thlb, factors = apply_faib_thlb._calibrate(
        _fragments(), aflb, thlb, inside, target_aflb=100.0, target_thlb=25.0
    )

    assert land_base.tolist() == [50.0, 50.0]
    assert factors["aflb_scale"] == 0.5


def test_a_calibrated_overlay_cannot_give_a_stand_more_than_its_own_area() -> None:
    """The residual is spread over the capacity the stands have, and cannot exceed it."""

    aflb, thlb, inside = _layer_inside_one_stand()
    with pytest.raises(SystemExit, match="cannot carry more than its own area"):
        apply_faib_thlb._calibrate(
            _fragments(), aflb, thlb, inside, target_aflb=200.0, target_thlb=400.0
        )
