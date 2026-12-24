"""The batch driver builds the upstream and stops; the legacy compile is opt-in."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import geopandas as gpd
import pytest
from shapely.geometry import box

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "build_full_batch.py"
spec = importlib.util.spec_from_file_location("build_full_batch", SCRIPT)
assert spec is not None and spec.loader is not None
batch = importlib.util.module_from_spec(spec)
spec.loader.exec_module(batch)

ROW = {"slug": "tsa-99", "tsa_code": "99"}


def _stub(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> list[list[str]]:
    """Stub the lane's heavy steps and return the commands that were run."""

    commands: list[list[str]] = []

    def fake_run(command, **kwargs):  # noqa: ANN001, ANN003 - stub
        commands.append(list(command))

    monkeypatch.setattr(batch, "_run", fake_run)
    monkeypatch.setattr(batch, "_clip_vri", lambda *args, **kwargs: None)
    monkeypatch.setattr(batch, "_write_profiles", lambda *args, **kwargs: None)
    monkeypatch.setattr(
        batch,
        "_prepare_clipped_fragments",
        lambda *args, **kwargs: commands.append(["prepare_clipped_fragments"]),
    )
    boundary = gpd.GeoDataFrame(
        {"tsa_code": ["99"]},
        geometry=[box(0, 0, 1000, 1000)],
        crs="EPSG:3005",
    )
    monkeypatch.setattr(batch.gpd, "read_file", lambda *args, **kwargs: boundary.copy())
    # the boundary catalogue is a generated, untracked input; the tests point at
    # their own so they do not depend on it being present
    catalogue = tmp_path / "tsa_boundaries.gpkg"
    catalogue.write_bytes(b"")
    monkeypatch.setattr(batch, "BOUNDARIES", catalogue)
    return commands


def test_the_driver_stops_at_the_curve_contract_instead_of_running_generic_btc(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The driver refuses generic lane-input BTC curves and never imports."""

    commands = _stub(monkeypatch, tmp_path)
    with pytest.raises(RuntimeError, match="generic lane-input BTC curve generation has been removed"):
        batch.build_one(
            ROW,
            vri_rows=None,
            force=False,
            thlb_split=False,
            target_strata=8,
            instance_root=tmp_path / "tsa-99",
            tipsy_source=tmp_path / "tipsy-database",
        )

    flat = [" ".join(command) for command in commands]
    assert any("femic run" in text for text in flat)
    assert not any("femic export patchworks" in text for text in flat)
    assert not any(text.startswith("ws4 build") for text in flat)
    assert not any("import_built_full_instance" in text for text in flat)


def test_the_legacy_flag_cannot_bypass_the_curve_contract_guard(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The legacy lineage also stops before an unapproved curve source."""

    commands = _stub(monkeypatch, tmp_path)
    with pytest.raises(RuntimeError, match="generic lane-input BTC curve generation has been removed"):
        batch.build_one(
            ROW,
            vri_rows=None,
            force=False,
            thlb_split=False,
            target_strata=8,
            legacy=True,
            instance_root=tmp_path / "tsa-99",
            tipsy_source=tmp_path / "tipsy-database",
        )
    assert not any(text.startswith("ws4 build") for text in [" ".join(command) for command in commands])


def test_the_driver_refuses_to_run_without_the_tipsy_database(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The TIPSY database is a licensed install; its location is never assumed."""

    _stub(monkeypatch, tmp_path)
    monkeypatch.delenv(batch.TIPSY_SOURCE_ENV, raising=False)
    with pytest.raises(RuntimeError, match="TIPSY database"):
        batch.build_one(
            ROW,
            vri_rows=None,
            force=False,
            thlb_split=False,
            target_strata=8,
            instance_root=tmp_path / "tsa-99",
        )


def test_the_driver_refuses_to_run_without_the_boundary_catalogue(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The boundary catalogue is generated; its absence is a clear stop."""

    _stub(monkeypatch, tmp_path)
    monkeypatch.setattr(batch, "BOUNDARIES", tmp_path / "missing.gpkg")
    with pytest.raises(SystemExit, match="build_catalog.py"):
        batch.build_one(
            ROW,
            vri_rows=None,
            force=False,
            thlb_split=False,
            target_strata=8,
            instance_root=tmp_path / "tsa-99",
            tipsy_source=tmp_path / "tipsy-database",
        )


def test_a_forced_rebuild_moves_the_lane_aside_instead_of_deleting_it(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A lane can hold inputs the driver did not write, so force never deletes it."""

    _stub(monkeypatch, tmp_path)
    lane = tmp_path / "tsa-99"
    (lane / "reference").mkdir(parents=True)
    (lane / "reference" / "01tsdp16.txt").write_text("the published data package", encoding="utf-8")

    with pytest.raises(RuntimeError, match="generic lane-input BTC curve generation has been removed"):
        batch.build_one(
            ROW,
            vri_rows=None,
            force=True,
            thlb_split=False,
            target_strata=8,
            instance_root=lane,
            tipsy_source=tmp_path / "tipsy-database",
        )

    kept = list(tmp_path.glob("tsa-99.superseded-*"))
    assert len(kept) == 1
    assert (kept[0] / "reference" / "01tsdp16.txt").read_text(encoding="utf-8") == (
        "the published data package"
    )
    assert not (lane / "reference").exists()
