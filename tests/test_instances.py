from __future__ import annotations

import os
from pathlib import Path

import pytest

INSTANCES_DIR = Path(os.environ.get("TSA_INSTANCES_ROOT", Path(__file__).resolve().parents[1] / "instances"))
pytestmark = pytest.mark.skipif(
    not (INSTANCES_DIR / "tsa-01" / "instance.json").exists(),
    reason="portal instances are not packaged in this checkout",
)

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "data" / "catalog" / "tsa_catalog.json"
INSTANCES = Path(os.environ.get("TSA_INSTANCES_ROOT", ROOT / "instances"))


def _rows() -> list[dict[str, object]]:
    return json.loads(CATALOG.read_text(encoding="utf-8"))["tsas"]


def test_every_tsa_has_a_ws4_and_fhops_instance() -> None:
    missing = []
    for row in _rows():
        root = INSTANCES / str(row["slug"])
        required = [
            root / "instance.json",
            root / "ws4" / "recipe.xml",
            root / "ws4" / "build" / "compiled" / "manifest.json",
            root / "ws4" / "schedules" / "screening.csv",
            root / "ws4" / "runs" / "screening" / "account_values.csv",
            root / "fhops" / "scenario.yaml",
            root / "fhops" / "heur_solution.csv",
            root / "fhops" / "summary.json",
        ]
        for path in required:
            if not path.exists():
                missing.append(str(path.relative_to(ROOT)))
    assert not missing, f"missing instance artifacts: {missing[:10]}"


def test_instance_contract_is_consistent() -> None:
    for row in _rows():
        payload = json.loads(
            (INSTANCES / str(row["slug"]) / "instance.json").read_text(encoding="utf-8")
        )
        assert payload["tsa_code"] == row["tsa_code"]
        assert payload["aac_m3"] == int(row["aac_m3"])
        assert payload["model_status"] in {"screening", "full", "full_sample"}
        assert payload["grid"]["blocks"] > 0
        assert payload["ws4"]["scheduled_blocks"] > 0
        assert payload["ws4"]["scheduled_volume_m3"] > 0
        assert payload["fhops"]["solution_rows"] > 0
        assert payload["fhops"]["blocks_assigned"] > 0
        if payload["model_status"] in {"full", "full_sample"}:
            assert payload["full_source"]
        if payload["model_status"] == "full":
            assert payload["grid"]["blocks"] > 1000
