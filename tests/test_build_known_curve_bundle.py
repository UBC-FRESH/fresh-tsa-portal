from __future__ import annotations

import importlib.util
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "build_known_curve_bundle.py"
spec = importlib.util.spec_from_file_location("build_known_curve_bundle", SCRIPT)
assert spec is not None and spec.loader is not None
builder = importlib.util.module_from_spec(spec)
spec.loader.exec_module(builder)


def _bundle(root: Path, *, treated_y: list[float], au_rows: list[int]) -> None:
    root.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(
        [
            {
                "au_id": au_id,
                "tsa": 99,
                "stratum_code": "CWH_HW",
                "si_level": "L",
                "canfi_species": 402,
                "source_local_au_id": au_id,
                "source_managed_local_au_id": au_id,
                "source_unmanaged_local_au_id": au_id,
                "untreated_curve_id": au_id,
                "treated_curve_id": au_id + 20000,
                "unmanaged_curve_id": au_id,
                "managed_curve_id": au_id + 20000,
            }
            for au_id in au_rows
        ]
    ).to_csv(root / "au_table.csv", index=False)
    pd.DataFrame(
        [
            {"curve_id": au_id, "curve_type": "untreated"}
            for au_id in au_rows
        ]
        + [{"curve_id": au_id + 20000, "curve_type": "treated"} for au_id in au_rows]
    ).to_csv(root / "curve_table.csv", index=False)
    rows = []
    for au_id in au_rows:
        for age, y in zip((0, 50, 100, 150), (0.0, 100.0, 200.0, 250.0)):
            rows.append({"curve_id": au_id, "x": age, "y": y})
        for age, y in zip((0, 50, 100, 150), treated_y):
            rows.append({"curve_id": au_id + 20000, "x": age, "y": y})
    pd.DataFrame(rows).to_csv(root / "curve_points_table.csv", index=False)


def test_known_curve_bundle_replaces_only_the_managed_curves(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(builder, "INSTANCES", tmp_path / "instances")
    monkeypatch.setattr(builder, "WORKSPACE", tmp_path)
    _bundle(tmp_path / "instances" / "tsa-99" / "provenance" / "model_input_bundle_tsr", treated_y=[0.0, 300.0, 500.0, 600.0], au_rows=[99000])
    lane = tmp_path / "lane"
    _bundle(lane / "data" / "model_input_bundle", treated_y=[0.0, 3488.0, 3488.0, 3488.0], au_rows=[99000])
    payload = builder.build("tsa-99", lane)
    assert payload["source"]["kind"] == "model_input_bundle_tsr"
    assert payload["replaced_curves"] == 2
    points = pd.read_csv(lane / "data" / "model_input_bundle_tsr" / "curve_points_table.csv")
    treated = points[points["curve_id"] == 119000].sort_values("x")["y"].to_list()
    assert treated == [0.0, 300.0, 500.0, 600.0]
    assert (lane / "data" / "model_input_bundle_tsr.summary.json").is_file()


def test_known_curve_bundle_fails_when_source_misses_an_au(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(builder, "INSTANCES", tmp_path / "instances")
    monkeypatch.setattr(builder, "WORKSPACE", tmp_path)
    _bundle(tmp_path / "instances" / "tsa-99" / "provenance" / "model_input_bundle_tsr", treated_y=[0.0, 300.0, 500.0, 600.0], au_rows=[99000])
    lane = tmp_path / "lane"
    _bundle(lane / "data" / "model_input_bundle", treated_y=[0.0, 100.0, 200.0, 250.0], au_rows=[99000, 99001])
    with pytest.raises(SystemExit, match="does not cover"):
        builder.build("tsa-99", lane)


def test_known_curve_bundle_refuses_the_forbidden_bridge_value(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(builder, "INSTANCES", tmp_path / "instances")
    monkeypatch.setattr(builder, "WORKSPACE", tmp_path)
    _bundle(tmp_path / "instances" / "tsa-99" / "provenance" / "model_input_bundle_tsr", treated_y=[0.0, 100.0, 3488.0, 3488.0], au_rows=[99000])
    lane = tmp_path / "lane"
    _bundle(lane / "data" / "model_input_bundle", treated_y=[0.0, 100.0, 200.0, 250.0], au_rows=[99000])
    with pytest.raises(SystemExit, match="forbidden bridge"):
        builder.build("tsa-99", lane)
