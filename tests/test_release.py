from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
RELEASE = ROOT / "releases" / "bc-scale-v1.1"
pytestmark = pytest.mark.skipif(
    not (RELEASE / "release_manifest.json").is_file(),
    reason="bc-scale-v1.1 release bundle is not built in this checkout",
)


def test_release_manifest_counts_and_gate() -> None:
    manifest = json.loads((RELEASE / "release_manifest.json").read_text(encoding="utf-8"))
    summary = json.loads((RELEASE / "provincial_summary.json").read_text(encoding="utf-8"))
    assert manifest["schema_version"] == "fresh.tsa_portal.bc_scale_release.v1"
    assert manifest["gate"]["passed"] is True
    assert manifest["gate"]["validated"] == 35
    assert manifest["gate"]["review"] == 0
    assert manifest["gate"]["screening_only"] == 2
    assert len(manifest["instances"]) == 35
    assert manifest["problems"] == []
    assert summary["tsa_count"] == 35
    assert summary["all_feasible"] is True


def test_release_checksums() -> None:
    for line in (RELEASE / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        expected, name = line.split("  ", 1)
        digest = hashlib.sha256((RELEASE / name).read_bytes()).hexdigest()
        assert digest == expected


def test_release_verifier_passes() -> None:
    result = subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts" / "verify_bc_scale_release.py"),
            "--release",
            str(RELEASE),
            "--skip-instance-files",
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    assert result.returncode == 0, result.stdout + result.stderr


def test_release_api_and_page() -> None:
    from fastapi.testclient import TestClient

    from portal.app import app

    client = TestClient(app)
    payload = client.get("/api/release")
    assert payload.status_code == 200
    body = payload.json()
    assert body["available"] is True
    assert body["manifest"]["gate"]["validated"] == 35
    page = client.get("/release")
    assert page.status_code == 200
    assert "BC-scale v1" in page.text
    assert "35" in page.text
