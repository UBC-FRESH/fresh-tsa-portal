from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "data" / "catalog" / "tsa_catalog.json"
BOUNDARIES = ROOT / "data" / "catalog" / "tsa_boundaries.geojson"


def test_catalog_has_all_current_tsas() -> None:
    payload = json.loads(CATALOG.read_text(encoding="utf-8"))
    rows = payload["tsas"]
    assert payload["tsa_count"] == 37
    assert len(rows) == 37
    assert len({row["tsa_code"] for row in rows}) == 37
    assert len({row["slug"] for row in rows}) == 37
    assert all(float(row["area_ha"]) > 0 for row in rows)
    assert all(int(row["aac_m3"]) > 0 for row in rows)


def test_catalog_aac_total_matches_province() -> None:
    payload = json.loads(CATALOG.read_text(encoding="utf-8"))
    assert sum(int(row["aac_m3"]) for row in payload["tsas"]) == 44_372_144


def test_catalog_geometry_is_present() -> None:
    assert BOUNDARIES.exists()
    payload = json.loads(BOUNDARIES.read_text(encoding="utf-8"))
    assert payload["type"] == "FeatureCollection"
    assert len(payload["features"]) == 37
    codes = {feature["properties"]["tsa_code"] for feature in payload["features"]}
    assert len(codes) == 37
