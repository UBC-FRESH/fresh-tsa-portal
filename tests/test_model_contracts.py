from __future__ import annotations

from pathlib import Path

import pytest

import check_model_contracts as gate
import model_contracts

PORTAL = Path(__file__).resolve().parents[1]
DATASET = PORTAL.parent / "tsa-instances-consistent"
CONTRACTS = PORTAL / "workflows" / "freshforge" / "model_contracts"
REBUILT = (
    "tsa-02", "tsa-04", "tsa-10", "tsa-14", "tsa-15", "tsa-17", "tsa-20",
    "tsa-22", "tsa-25", "tsa-27", "tsa-30", "tsa-31", "tsa-38", "tsa-43",
)


def test_every_contract_is_present_and_well_formed() -> None:
    if not DATASET.is_dir():
        pytest.skip("consistent instance bundle not available")
    paths = sorted(CONTRACTS.glob("tsa-*.yaml"))
    assert len(paths) == 35
    for path in paths:
        slug = path.stem
        contract = model_contracts.load_contract(slug)
        assert contract["slug"] == slug
        assert contract["status"] in {"canonical", "documented_special_workflow"}
        assert contract["status"] != "lane_generated_unverified"
        canonical = contract["canonical"]
        assert canonical.get("analysis_units", 0) > 0
        assert canonical.get("curve_bundle_sha256")
        source = model_contracts.resolve_source_path(str(canonical["curve_bundle"]))
        assert source.exists(), f"{slug}: missing curve source {source}"
        assert model_contracts.source_digest(canonical["curve_bundle_kind"], source) == canonical["curve_bundle_sha256"]


def test_rebuilt_contracts_declare_their_published_regeneration_source() -> None:
    for slug in REBUILT:
        contract = model_contracts.load_contract(slug)
        declaration = contract["canonical"]["regeneration_rebuild"]
        assert declaration["builder"].startswith("build_tsa_")
        assumptions = PORTAL / declaration["assumptions_file"]
        assert assumptions.is_file()
        assert declaration["caveats"]
        assert contract["canonical"]["curve_bundle"].endswith("/provenance/model_input_bundle_tsr")


def test_contract_gate_passes_for_a_rebuilt_instance() -> None:
    if not DATASET.is_dir():
        pytest.skip("consistent instance bundle not available")
    errors, warnings = gate.check_contract("tsa-04")
    assert errors == []
    assert warnings == []
