"""The workflow-recipe checker rejects a recipe that hides what a stage does."""

from __future__ import annotations

from pathlib import Path

import pytest
import yaml

import check_workflow_recipes as checker

ROOT = Path(__file__).resolve().parents[1]
CONTRACT = ROOT / "workflows" / "freshforge" / "stages.yaml"


def contract() -> dict:
    """Return the stage contract."""

    return yaml.safe_load(CONTRACT.read_text(encoding="utf-8"))


def recipe(tmp_path: Path, nodes: list[dict], workflow_id: str = "tsa99_model_build") -> Path:
    """Write a recipe and return its path."""

    path = tmp_path / f"{workflow_id}.yaml"
    path.write_text(
        yaml.safe_dump(
            {
                "workflow": {
                    "id": workflow_id,
                    "name": "test build",
                    "description": "a recipe for the checker",
                },
                "nodes": nodes,
            }
        ),
        encoding="utf-8",
    )
    return path


def good_node(**overrides) -> dict:
    """Return a node that satisfies the contract."""

    node = {
        "id": "compile_dataset",
        "provider": "femic.run_command",
        "description": "compiles the dataset",
        "outputs": {"command_result": "dataset"},
        "artifacts": {"dataset": "build/tsa-99/ws4/build/compiled-tsr"},
        "provenance": {
            "stage": "compile_dataset",
            "invariants": ["every_fragment_compiled"],
            "evidence": ["build/tsa-99/ws4/build/compiled-tsr/manifest.json"],
        },
        "parameters": {
            "command": "ws4 build",
            "args": ["--out", "build/tsa-99/ws4/build/compiled-tsr"],
        },
    }
    node.update(overrides)
    return node


def geometry_node() -> dict:
    """Return an instance-geometry node that satisfies the contract."""

    return {
        "id": "instance_geometry",
        "provider": "femic.run_script",
        "description": "writes the block centroids",
        "outputs": {"script_result": "geometry"},
        "artifacts": {"centroids": "build/tsa-99/ws4/geometry/blocks.geojson"},
        "provenance": {
            "stage": "instance_geometry",
            "invariants": ["geometry_covers_every_block"],
            "evidence": ["build/tsa-99/ws4/geometry/blocks.summary.json"],
        },
        "parameters": {
            "script": "scripts/build_instance_geometry.py",
            "args": ["--out", "build/tsa-99/ws4/geometry/blocks.geojson"],
        },
    }


def rules(findings: list[dict]) -> set[str]:
    """Return the rules that fired."""

    return {item["rule"] for item in findings}


def test_the_repository_recipes_pass() -> None:
    """Every recipe in the repository satisfies the contract."""

    findings: list[dict] = []
    for path in sorted((ROOT / "workflows" / "freshforge").glob("*.yaml")):
        if path.name == "stages.yaml":
            continue
        findings.extend(checker.check_recipe(path, contract()))
    assert findings == []


def test_a_node_without_a_stage_is_rejected(tmp_path: Path) -> None:
    """A node that declares no stage is rejected."""

    node = good_node()
    node["provenance"].pop("stage")
    findings = checker.check_recipe(recipe(tmp_path, [node, geometry_node()]), contract())
    assert "node.stage" in rules(findings)


def test_a_node_without_invariants_is_rejected(tmp_path: Path) -> None:
    """A node that declares no invariant is rejected."""

    node = good_node()
    node["provenance"]["invariants"] = []
    findings = checker.check_recipe(recipe(tmp_path, [node, geometry_node()]), contract())
    assert "node.invariants" in rules(findings)


def test_an_unknown_invariant_is_rejected(tmp_path: Path) -> None:
    """An invariant the contract does not declare for the stage is rejected."""

    node = good_node()
    node["provenance"]["invariants"] = ["not_a_real_invariant"]
    findings = checker.check_recipe(recipe(tmp_path, [node, geometry_node()]), contract())
    assert "node.invariant_unknown" in rules(findings)


def test_an_absolute_path_is_rejected(tmp_path: Path) -> None:
    """A machine-specific path is rejected."""

    node = good_node()
    machine = "/" + "srv/shared-data/gep/ws4/dataset"
    node["parameters"]["args"] = ["--out", machine]
    node["artifacts"] = {"dataset": machine}
    findings = checker.check_recipe(recipe(tmp_path, [node, geometry_node()]), contract())
    assert "path.absolute" in rules(findings)


def test_a_write_into_a_dataset_directory_is_rejected(tmp_path: Path) -> None:
    """A stage that is not the compiler may not write inside a dataset."""

    node = good_node()
    node["id"] = "base_case_seed"
    node["provenance"]["stage"] = "base_case"
    node["provenance"]["invariants"] = ["outputs_outside_the_dataset"]
    node["artifacts"] = {"schedule": "build/tsa-99/ws4/build/compiled-tsr/schedule.csv"}
    node["parameters"] = {
        "script": "scripts/build_profile_schedule.py",
        "args": ["--out", "build/tsa-99/ws4/build/compiled-tsr/schedule.csv"],
    }
    findings = checker.check_recipe(recipe(tmp_path, [node, geometry_node()]), contract())
    assert "path.dataset_write" in rules(findings)


def test_a_write_into_the_shared_bundle_is_rejected(tmp_path: Path) -> None:
    """Only the import stage may write into the shared instance bundle."""

    node = good_node()
    node["id"] = "base_case_seed"
    node["provenance"]["stage"] = "base_case"
    node["provenance"]["invariants"] = ["outputs_outside_the_dataset"]
    node["artifacts"] = {"schedule": "tsa-instances-consistent/tsa-99/ws4/runs/schedule.csv"}
    node["parameters"] = {
        "script": "scripts/build_profile_schedule.py",
        "args": ["--out", "tsa-instances-consistent/tsa-99/ws4/runs/schedule.csv"],
    }
    findings = checker.check_recipe(recipe(tmp_path, [node, geometry_node()]), contract())
    assert "path.bundle_write" in rules(findings)


def test_a_recipe_that_compiles_without_geometry_is_rejected(tmp_path: Path) -> None:
    """A recipe that compiles a dataset must build the geometry that belongs to it."""

    findings = checker.check_recipe(recipe(tmp_path, [good_node()]), contract())
    assert "workflow.geometry_missing" in rules(findings)


def test_an_artifact_the_command_does_not_write_is_rejected(tmp_path: Path) -> None:
    """A declared artifact the command never writes is rejected."""

    node = good_node()
    node["artifacts"] = {"dataset": "build/tsa-99/ws4/build/somewhere-else"}
    findings = checker.check_recipe(recipe(tmp_path, [node, geometry_node()]), contract())
    assert "node.artifact_not_written" in rules(findings)


def test_a_path_naming_another_tsa_is_rejected(tmp_path: Path) -> None:
    """A recipe for one TSA may not point at another."""

    node = good_node()
    node["artifacts"] = {"dataset": "build/tsa-07/ws4/build/compiled-tsr"}
    node["parameters"]["args"] = ["--out", "build/tsa-07/ws4/build/compiled-tsr"]
    findings = checker.check_recipe(recipe(tmp_path, [node, geometry_node()]), contract())
    assert "path.tsa_mismatch" in rules(findings)


def test_a_machine_path_in_a_script_the_recipe_calls_is_rejected(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The scripts a recipe calls are scanned for absolute machine paths."""

    scripts = tmp_path / "scripts"
    scripts.mkdir()
    (scripts / "build_thing.py").write_text(
        'DEFAULT = "' + "/" + "srv/shared-data/gep/ws4/spatial-thlb/tsa99.tsa99_thlb.gdb" + '"\n',
        encoding="utf-8",
    )
    monkeypatch.setattr(checker, "ROOT", tmp_path)
    node = good_node()
    node["id"] = "thlb_overlay"
    node["provenance"]["stage"] = "thlb_overlay"
    node["provenance"]["invariants"] = ["source_identity_preserved"]
    node["parameters"] = {
        "script": "scripts/build_thing.py",
        "args": [
            "--fragments",
            "build/tsa-99/fragments.shp",
            "--thlb",
            "spatial-thlb/tsa99.tsa99_thlb.gdb",
            "--target-aflb-ha",
            "100",
            "--target-thlb-ha",
            "50",
            "--out",
            "build/tsa-99/fragments.parquet",
        ],
    }
    node["artifacts"] = {"fragments": "build/tsa-99/fragments.parquet"}
    findings = checker.check_recipe(recipe(tmp_path, [node, geometry_node()]), contract())
    assert "script.machine_path" in rules(findings)


def test_a_write_into_another_repository_needs_a_declared_lane(tmp_path: Path) -> None:
    """A recipe may write into another repository's tree only when it says so."""

    node = good_node()
    node["parameters"]["args"] = ["--out", "femic/external/femic-tsa99/ws4/build/compiled-tsr"]
    node["artifacts"] = {"dataset": "femic/external/femic-tsa99/ws4/build/compiled-tsr"}

    undeclared = checker.check_recipe(recipe(tmp_path, [node, geometry_node()]), contract())
    assert "path.other_repository_write" in rules(undeclared)

    declared = checker.check_recipe(
        recipe(tmp_path, [node, geometry_node()], workflow_id="tsa99_model_build"),
        contract(),
    )
    assert "path.other_repository_write" in rules(declared)


def test_a_declared_external_lane_satisfies_the_rule(tmp_path: Path) -> None:
    """The declaration names the lane and the reason."""

    node = good_node()
    node["parameters"]["args"] = ["--out", "femic/external/femic-tsa99/ws4/build/compiled-tsr"]
    node["artifacts"] = {"dataset": "femic/external/femic-tsa99/ws4/build/compiled-tsr"}
    path = recipe(tmp_path, [node, geometry_node()])
    document = yaml.safe_load(path.read_text(encoding="utf-8"))
    document["workflow"]["external_lanes"] = [
        {"path": "femic/external/femic-tsa99", "reason": "the lane lives there"}
    ]
    path.write_text(yaml.safe_dump(document), encoding="utf-8")

    findings = checker.check_recipe(path, contract())
    assert "path.other_repository_write" not in rules(findings)


def test_an_external_lane_without_a_reason_is_rejected(tmp_path: Path) -> None:
    """A declaration has to say why."""

    node = good_node()
    path = recipe(tmp_path, [node, geometry_node()])
    document = yaml.safe_load(path.read_text(encoding="utf-8"))
    document["workflow"]["external_lanes"] = [{"path": "femic/external/femic-tsa99"}]
    path.write_text(yaml.safe_dump(document), encoding="utf-8")

    findings = checker.check_recipe(path, contract())
    assert "workflow.external_lane" in rules(findings)

