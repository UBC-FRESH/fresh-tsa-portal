"""The dataset consistency validator fails on a real deviation."""

from __future__ import annotations

import json
from pathlib import Path

import pandas as pd

import validate_dataset_consistency as validator

TRACK = "AU(1)+IFM(managed)+ORIGIN(natural)+SILV_STATE(baseline)+RETENTION(0.5)+treatment()"


def build_dataset(root: Path, **overrides: object) -> Path:
    """Write a conforming dataset, with the given overrides applied."""

    root.mkdir(parents=True, exist_ok=True)
    tables = {
        "fragments": pd.DataFrame(
            [{"fragment_id": 1, "block_id": 1, "area_ha": 1.0, "age": 10, "track_id": 1}]
        ),
        "blocks": pd.DataFrame([{"block_id": 1, "track_id": 1, "offset": 0, "area_ha": 1.0}]),
        "tracks": pd.DataFrame([{"track_id": 1, "name": overrides.get("track", TRACK)}]),
        "strata": pd.DataFrame([{"track_id": 1, "offset": 0, "next_age": 100, "cycle": 0}]),
        "treatments": pd.DataFrame(
            [
                {
                    "track_id": 1,
                    "begin": 0,
                    "end": 10,
                    "treatment": "CC",
                    "new_track": 1,
                    "offset": 0,
                    "retain": 0,
                }
            ]
        ),
        "curves": pd.DataFrame([{"curve_id": 1, "x": 0.0, "y": 0.0}]),
        "features": pd.DataFrame(
            [{"track_id": 1, "label": overrides.get("feature", "feature.Area.managed"), "curve_id": 1}]
        ),
        "products": pd.DataFrame(
            [{"track_id": 1, "treatment": "CC", "label": "product.Yield.managed.Total", "curve_id": 1}]
        ),
        "protoaccounts": pd.DataFrame(
            [{"group": "_MANAGED_", "attribute": "feature.Area.managed", "account": "feature.Area.managed", "sum": 1.0}]
        ),
        "accounts": pd.DataFrame(
            [
                {
                    "group": "_MANAGED_",
                    "attribute": "feature.Area.managed",
                    "account": overrides.get("account", "feature.Area.managed"),
                    "sum": 1.0,
                }
            ]
        ),
        "groups": pd.DataFrame([{"block_id": 1, "group": "forest"}]),
        "messages": pd.DataFrame([{"severity": "info", "message": "ok"}]),
    }
    for name, frame in tables.items():
        if name in overrides.get("drop", ()):  # type: ignore[operator]
            continue
        frame.to_parquet(root / f"{name}.parquet", index=False)
    manifest = {
        "schema_version": overrides.get("schema_version", validator.SCHEMA_VERSION),
        "tables": {name: {} for name in tables if name not in overrides.get("drop", ())},
        "sources": [],
        "options": {},
        "metadata": {},
    }
    (root / "manifest.json").write_text(json.dumps(manifest), encoding="utf-8")
    return root


def test_a_conforming_dataset_has_no_violations(tmp_path: Path) -> None:
    """A dataset that follows the contract passes."""

    result = validator.check_dataset(build_dataset(tmp_path / "ds"))
    assert result["violations"] == []


def test_a_missing_table_is_reported(tmp_path: Path) -> None:
    """A dataset without a schema table fails."""

    result = validator.check_dataset(build_dataset(tmp_path / "ds", drop=("groups",)))
    assert any("groups" in violation for violation in result["violations"])


def test_an_unknown_feature_label_is_reported(tmp_path: Path) -> None:
    """A feature label outside the vocabulary fails."""

    result = validator.check_dataset(
        build_dataset(tmp_path / "ds", feature="feature.Area.visual.PR")
    )
    assert any("outside the vocabulary" in violation for violation in result["violations"])


def test_a_different_track_grammar_is_reported(tmp_path: Path) -> None:
    """A track name with different token keys fails."""

    result = validator.check_dataset(
        build_dataset(tmp_path / "ds", track="AU(1)+IFM(managed)+ORIGIN(natural)")
    )
    assert any("track grammar" in violation for violation in result["violations"])


def test_an_account_without_an_attribute_is_reported(tmp_path: Path) -> None:
    """An account naming an attribute the dataset does not carry fails."""

    result = validator.check_dataset(
        build_dataset(tmp_path / "ds", account="feature.Area.og1.MISSING")
    )
    assert any("does not carry" in violation for violation in result["violations"])


def test_a_wrong_schema_version_is_reported(tmp_path: Path) -> None:
    """A manifest with another schema version fails."""

    result = validator.check_dataset(build_dataset(tmp_path / "ds", schema_version="9.9"))
    assert any("schema_version" in violation for violation in result["violations"])
