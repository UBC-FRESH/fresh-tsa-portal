from __future__ import annotations

import os
from pathlib import Path

import pytest

_ARCHIVE_INSTANCES = Path(__file__).resolve().parents[1] / "instances"
_CONSISTENT_INSTANCES = Path(__file__).resolve().parents[2] / "tsa-instances-consistent"
_DEFAULT_INSTANCES = _CONSISTENT_INSTANCES if _CONSISTENT_INSTANCES.is_dir() else _ARCHIVE_INSTANCES
INSTANCES_DIR = Path(os.environ.get("TSA_INSTANCES_ROOT", _DEFAULT_INSTANCES))
pytestmark = pytest.mark.skipif(
    not (INSTANCES_DIR / "tsa-01" / "instance.json").exists(),
    reason="portal instances are not packaged in this checkout",
)

from fastapi.testclient import TestClient

from portal.app import app


def test_index_renders() -> None:
    client = TestClient(app)
    response = client.get("/")
    assert response.status_code == 200
    assert "BC Open Wood Supply Portal" in response.text
    assert "All 37 TSAs" in response.text


def test_api_health_and_catalog() -> None:
    client = TestClient(app)
    health = client.get("/api/health")
    assert health.status_code == 200
    assert health.json()["tsa_count"] == 37
    assert health.json()["full_count"] >= 10
    assert (
        health.json()["full_count"]
        + health.json()["full_sample_count"]
        + health.json()["screening_count"]
        == 37
    )
    catalog = client.get("/api/catalog")
    assert catalog.status_code == 200
    assert len(catalog.json()["catalog"]["tsas"]) == 37


def test_instance_page_and_geojson() -> None:
    import json
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    instances = [
        json.loads(path.read_text(encoding="utf-8"))
        for path in sorted((root / "instances").glob("tsa-*/instance.json"))
    ]
    row = next(
        (item for item in instances if item.get("model_status") == "screening"),
        None,
    )
    if row is None:
        return
    client = TestClient(app)
    slug = row["slug"]
    page = client.get(f"/tsa/{slug}")
    assert page.status_code == 200
    assert row["tsa_name"] in page.text
    assert "WS4 screening model" in page.text
    fragments = client.get(f"/tsa/{slug}/fragments.geojson")
    assert fragments.status_code == 200
    assert fragments.json()["type"] == "FeatureCollection"


def test_validated_instance_page_shows_model_metrics() -> None:
    client = TestClient(app)
    page = client.get("/tsa/tsa-24")
    assert page.status_code == 200
    assert "WS4 blocks" in page.text
    assert "Provenance quarantine" not in page.text


def test_validated_model_endpoint_is_200() -> None:
    client = TestClient(app)
    assert client.get("/tsa/tsa-07/model/").status_code == 200
    assert client.get("/provenance").status_code == 200


def test_release_page_renders() -> None:
    release = Path(__file__).resolve().parents[1] / "releases" / "bc-scale-v1.1" / "release_manifest.json"
    if not release.is_file():
        pytest.skip("bc-scale-v1.1 release bundle is not built")
    client = TestClient(app)
    page = client.get("/release")
    assert page.status_code == 200
    assert "BC-scale v1" in page.text


def test_instance_file_download() -> None:
    client = TestClient(app)
    response = client.get("/tsa/tsa-01/files/fhops/scenario.yaml")
    assert response.status_code == 200
    assert "num_days" in response.text


def test_unknown_tsa_is_404() -> None:
    client = TestClient(app)
    assert client.get("/tsa/tsa-99").status_code == 404


def test_every_catalog_tsa_has_a_page() -> None:
    import json
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    catalog = json.loads(
        (root / "data" / "catalog" / "tsa_catalog.json").read_text(encoding="utf-8")
    )
    client = TestClient(app)
    for row in catalog["tsas"]:
        response = client.get(f"/tsa/{row['slug']}")
        assert response.status_code == 200, row["slug"]
        assert row["tsa_name"] in response.text


def test_qa_page_and_api() -> None:
    client = TestClient(app)
    page = client.get("/qa")
    assert page.status_code == 200
    assert "Instance metrics" in page.text
    api = client.get("/api/qa")
    assert api.status_code == 200
    payload = api.json()
    assert payload["summary"]["instances"] == 37


def test_calibration_page_and_api() -> None:
    client = TestClient(app)
    page = client.get("/calibration")
    assert page.status_code == 200
    assert "AAC vs modelled capacity" in page.text
    api = client.get("/api/calibration")
    assert api.status_code == 200
    payload = api.json()
    assert payload["summary"]["instances"] == 37


def test_harvest_periods_are_labelled() -> None:
    client = TestClient(app)
    page = client.get("/tsa/tsa-46")
    assert page.status_code == 200
    assert "Volume per period" in page.text
    assert "Annualized" in page.text
    assert "per 10-year period" in page.text


def test_tsr_cross_check_is_exposed() -> None:
    client = TestClient(app)
    page = client.get("/tsa/tsa-46")
    assert page.status_code == 200
    assert (
        "GBR spatial THLB cross-check" in page.text
        or "Official TSR cross-check" in page.text
    )
    api = client.get("/api/tsr/tsa-26")
    assert api.status_code == 200
    assert api.json()["land_base"]["thlb_ha"]["ha"] == 1020699


def test_dashboard_page_and_api() -> None:
    client = TestClient(app)
    page = client.get("/dashboard")
    assert page.status_code == 200
    assert "Analytics dashboard" in page.text
    assert "All BC" in page.text
    assert "By TSA" in page.text
    assert "By region" in page.text
    assert "By district" in page.text
    assert "Selkirk" in page.text
    api = client.get("/api/dashboard")
    assert api.status_code == 200
    payload = api.json()
    assert len(payload["tsas"]) == 37
    assert len(payload["regions"]) == 8
    assert len(payload["districts"]) == 23
    assert payload["totals"]["tsas"] == 37
    assert abs(payload["totals"]["aac_m3_per_year"] - 44372144.0) < 1
    assert abs(payload["totals"]["net_50"] - 163392639.8) < 1
    assert payload["ladder"][0]["level_pct"] == 50
    assert payload["ladder"][-1]["level_pct"] == 75


def test_dashboard_tsa_admin_mapping() -> None:
    client = TestClient(app)
    payload = client.get("/api/dashboard").json()
    by_code = {row["tsa_code"]: row for row in payload["tsas"]}
    assert by_code["01"]["district"] == "Selkirk"
    assert by_code["01"]["region"] == "Kootenay / Boundary"
    assert by_code["24"]["district"] == "Stuart Nechako"
    assert by_code["24"]["district_overlap_share"] < 1.0
    assert by_code["46"]["district"] == "North Island - Central Coast"
    assert by_code["46"]["aac_m3_per_year"] == 803000.0
