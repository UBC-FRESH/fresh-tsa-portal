#!/usr/bin/env python3
"""Check the instance-build workflow recipes against the stage contract.

The recipes in ``workflows/freshforge`` drive every instance build. The engine
validates that a node carries the keys its provider needs; it says nothing about
what a stage consumes, what it produces or what must hold afterwards. This
checker closes that gap: it reads the stage contract in
``workflows/freshforge/stages.yaml`` and rejects a recipe that runs a stage
without declaring it, that declares an artifact its command does not write, that
writes into a compiled dataset or the shared instance bundle, that carries an
absolute machine path, or that compiles a dataset without building the geometry
that belongs to it.

Usage:
    python scripts/check_workflow_recipes.py
    python scripts/check_workflow_recipes.py --json runtime/freshforge_recipe_check.json
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path
from typing import Any

import yaml

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_RECIPES = ROOT / "workflows" / "freshforge"
DEFAULT_CONTRACT = DEFAULT_RECIPES / "stages.yaml"

WRITE_ARGUMENTS = {
    "--out",
    "--output",
    "--out-dir",
    "--output-dir",
    "--checkpoint-out",
    "--dataset-out",
    "--summary",
}
DATASET_SEGMENTS = ("ws4/build", "ws4_matrix")
BUNDLE_SEGMENT = "tsa-instances-consistent"
# Trees that belong to another repository in the workspace. A recipe may write
# into one only when the workflow declares it as an external lane, with a reason.
OTHER_REPOSITORIES = ("femic/", "fresh-tipsy/", "fresh-community-forests/", "fresh-vdyp/")
TSA_PATTERN = re.compile(r"tsa[-_]?(\d{2})")
MACHINE_PATH = re.compile(r"""["'](/(?:srv|home|Users|mnt|opt|data)/[^"']*)["']""")


def _strings(value: Any) -> list[str]:
    """Return every string in a nested structure."""

    if isinstance(value, str):
        return [value]
    if isinstance(value, dict):
        return [text for item in value.values() for text in _strings(item)]
    if isinstance(value, (list, tuple)):
        return [text for item in value for text in _strings(item)]
    return []


def _argument_pairs(node: dict) -> list[tuple[str, str]]:
    """Return the node's ``--flag value`` pairs."""

    parameters = node.get("parameters") or {}
    args = parameters.get("args") or []
    pairs: list[tuple[str, str]] = []
    index = 0
    while index < len(args):
        token = args[index]
        if isinstance(token, str) and token.startswith("--") and index + 1 < len(args):
            pairs.append((token, str(args[index + 1])))
            index += 2
            continue
        index += 1
    return pairs


def _is_write(flag: str) -> bool:
    return flag in WRITE_ARGUMENTS or flag.endswith("-out") or flag.endswith("-dir")


def check_recipe(path: Path, contract: dict) -> list[dict]:
    """Return the findings for one recipe."""

    findings: list[dict] = []
    document = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    workflow = document.get("workflow") or {}
    nodes = document.get("nodes") or []
    stages = {stage["id"]: stage for stage in contract.get("stages", [])}
    order = [stage["id"] for stage in contract.get("stages", [])]

    def finding(rule: str, message: str, node_id: str | None = None) -> None:
        findings.append(
            {"recipe": path.name, "rule": rule, "node": node_id, "message": message}
        )

    for key in ("id", "name", "description"):
        if not str(workflow.get(key) or "").strip():
            finding("workflow.metadata", f"the workflow does not declare {key}")
    if not nodes:
        finding("workflow.nodes", "the workflow declares no nodes")
        return findings

    workflow_id = str(workflow.get("id") or "")
    match = TSA_PATTERN.search(workflow_id)
    tsa_code = match.group(1) if match else None

    external_lanes: list[dict] = []
    for entry in workflow.get("external_lanes") or []:
        if not isinstance(entry, dict) or not entry.get("path") or not entry.get("reason"):
            finding(
                "workflow.external_lane",
                "an external lane needs a path and a reason",
            )
            continue
        external_lanes.append(entry)
    declared_lanes = [str(entry["path"]).rstrip("/") for entry in external_lanes]

    used_stages: list[str] = []
    compiles = False
    has_geometry = False

    for node in nodes:
        node_id = str(node.get("id") or "<unnamed>")
        provenance = node.get("provenance") if isinstance(node.get("provenance"), dict) else {}
        stage_id = provenance.get("stage")
        covered = [stage_id] if stage_id else []
        covered += [item for item in (provenance.get("covers") or []) if item not in covered]
        covered.sort(key=lambda stage: order.index(stage) if stage in order else len(order))
        if not stage_id:
            finding("node.stage", "the node declares no provenance.stage", node_id)
        for stage in covered:
            if stage not in stages:
                finding("node.stage", f"stage '{stage}' is not in the contract", node_id)
                continue
            used_stages.append(stage)
            if stage == "compile_dataset":
                compiles = True
            if stage == "instance_geometry":
                has_geometry = True

        if not str(node.get("description") or "").strip():
            finding("node.description", "the node declares no description", node_id)
        artifacts = node.get("artifacts")
        if not artifacts:
            finding("node.artifacts", "the node declares no artifacts", node_id)
        if not provenance.get("invariants"):
            finding("node.invariants", "the node declares no provenance.invariants", node_id)
        if not provenance.get("evidence"):
            finding("node.evidence", "the node declares no provenance.evidence", node_id)

        declared_invariants = list(provenance.get("invariants") or [])
        known = {
            item["id"]
            for stage in covered
            if stage in stages
            for item in stages[stage].get("invariants", [])
        }
        for invariant in declared_invariants:
            if invariant not in known:
                finding(
                    "node.invariant_unknown",
                    f"invariant '{invariant}' is not declared for the stages this node covers",
                    node_id,
                )
        for stage in covered:
            if stage not in stages:
                continue
            stage_invariants = {item["id"] for item in stages[stage].get("invariants", [])}
            if not stage_invariants & set(declared_invariants):
                finding(
                    "node.stage_invariant_missing",
                    f"the node covers stage '{stage}' but declares none of its invariants",
                    node_id,
                )

        arguments = _argument_pairs(node)
        argument_values = [value for _flag, value in arguments]
        parameters = node.get("parameters") or {}
        instance_root = str(parameters.get("instance_root") or "").rstrip("/")
        write_roots = []
        for key in ("output_dir",):
            if parameters.get(key):
                write_roots.append(str(parameters[key]).rstrip("/"))
                if instance_root:
                    write_roots.append(f"{instance_root}/{str(parameters[key]).rstrip('/')}")
        writes_under = provenance.get("writes_under")
        if writes_under:
            if str(writes_under) not in argument_values and str(writes_under) not in _strings(
                parameters
            ):
                finding(
                    "node.writes_under_unknown",
                    f"provenance.writes_under '{writes_under}' is not a parameter of the node",
                    node_id,
                )
            write_roots.append(str(writes_under).rstrip("/"))
            if instance_root:
                write_roots.append(f"{instance_root}/{str(writes_under).rstrip('/')}")
        instance_arg = ""
        for flag, value in arguments:
            if flag in {"--instance-root", "--source-root"}:
                instance_arg = value.rstrip("/")
        acceptable = set(argument_values)
        if instance_arg:
            acceptable |= {f"{instance_arg}/{value.lstrip('/')}" for value in argument_values}
        for artifact in _strings(artifacts):
            for prefix in OTHER_REPOSITORIES:
                if not artifact.startswith(prefix):
                    continue
                if not any(
                    artifact.startswith(lane + "/") or artifact == lane
                    for lane in declared_lanes
                ):
                    finding(
                        "path.other_repository_write",
                        f"the artifact lies in another repository ({prefix}) and the "
                        f"workflow declares no external lane for it: {artifact}",
                        node_id,
                    )
            if artifact in acceptable:
                continue
            if any(artifact.startswith(root.rstrip("/") + "/") for root in write_roots):
                continue
            finding(
                "node.artifact_not_written",
                f"the artifact '{artifact}' is not written by the node's command",
                node_id,
            )

        for text in _strings(node):
            if text.startswith("/"):
                finding("path.absolute", f"absolute path '{text}'", node_id)

        for flag, value in arguments:
            if not _is_write(flag):
                continue
            if BUNDLE_SEGMENT in value and "import_instance" not in covered:
                finding(
                    "path.bundle_write",
                    f"{flag} writes into the shared instance bundle: {value}",
                    node_id,
                )
            for prefix in OTHER_REPOSITORIES:
                if not value.startswith(prefix):
                    continue
                if not any(value.startswith(lane + "/") or value == lane for lane in declared_lanes):
                    finding(
                        "path.other_repository_write",
                        f"{flag} writes into another repository ({prefix}) and the "
                        f"workflow declares no external lane for it: {value}",
                        node_id,
                    )
            if not ({"compile_dataset", "replace_curves"} & set(covered)) and any(
                segment in value for segment in DATASET_SEGMENTS
            ):
                finding(
                    "path.dataset_write",
                    f"{flag} writes inside a compiled dataset directory: {value}",
                    node_id,
                )

        script = (node.get("parameters") or {}).get("script")
        if isinstance(script, str):
            script_path = ROOT / script
            if script_path.is_file():
                for match in MACHINE_PATH.finditer(script_path.read_text(encoding="utf-8")):
                    finding(
                        "script.machine_path",
                        f"{script} carries the absolute path '{match.group(1)}'",
                        node_id,
                    )

        if stage_id == "thlb_overlay":
            flags = {flag for flag, _value in arguments}
            for required in ("--fragments", "--thlb", "--target-aflb-ha", "--target-thlb-ha"):
                if required not in flags:
                    finding("overlay.arguments", f"the overlay does not pass {required}", node_id)

        if tsa_code:
            for text in _strings(node):
                for code in TSA_PATTERN.findall(text):
                    if code != tsa_code:
                        finding(
                            "path.tsa_mismatch",
                            f"'{text}' names TSA {code}, the workflow is TSA {tsa_code}",
                            node_id,
                        )
            tsa_parameter = (node.get("parameters") or {}).get("tsa")
            if tsa_parameter is not None and str(tsa_parameter).zfill(2) != tsa_code:
                finding(
                    "path.tsa_mismatch",
                    f"the node's tsa parameter is {tsa_parameter}, the workflow is TSA {tsa_code}",
                    node_id,
                )

    positions = [order.index(stage) for stage in used_stages if stage in order]
    if positions != sorted(positions):
        finding("workflow.stage_order", f"the stages run out of order: {used_stages}")

    imports = "import_instance" in used_stages
    if (compiles or imports) and not has_geometry:
        waives = [
            node
            for node in nodes
            if isinstance(node.get("provenance"), dict)
            and "instance_geometry" in (node["provenance"].get("waives") or [])
        ]
        if not waives:
            finding(
                "workflow.geometry_missing",
                "the recipe compiles or imports a dataset but never builds the "
                "instance geometry",
            )
    return findings


def main() -> int:
    """Check every recipe and report the findings."""

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--recipes", type=Path, default=DEFAULT_RECIPES)
    parser.add_argument("--contract", type=Path, default=DEFAULT_CONTRACT)
    parser.add_argument("--json", type=Path, default=None)
    args = parser.parse_args()

    contract = yaml.safe_load(args.contract.read_text(encoding="utf-8"))
    recipes = sorted(path for path in args.recipes.glob("*.yaml") if path.name != "stages.yaml")
    findings: list[dict] = []
    for path in recipes:
        findings.extend(check_recipe(path, contract))

    payload = {
        "recipes": [path.name for path in recipes],
        "stages": [stage["id"] for stage in contract.get("stages", [])],
        "findings": findings,
        "errors": len(findings),
    }
    if args.json:
        args.json.parent.mkdir(parents=True, exist_ok=True)
        args.json.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    print(f"recipes checked: {len(recipes)}")
    for item in findings:
        node = f" [{item['node']}]" if item["node"] else ""
        print(f"  {item['recipe']}{node} {item['rule']}: {item['message']}")
    print(f"findings: {len(findings)}")
    return 1 if findings else 0


if __name__ == "__main__":
    sys.exit(main())
