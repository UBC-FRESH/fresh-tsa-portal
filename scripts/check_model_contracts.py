#!/usr/bin/env python3
"""Check every instance against its canonical model contract.

The gate fails when:

- a TSA has no model contract;
- the contract's source bundle/dataset is missing or its content fingerprint
  changed;
- the canonical dataset, run, summary, profile or targets do not exist or do
  not match the contract's block/profile/analysis-unit numbers;
- an instance points at a different dataset, run or curve source;
- a contract is explicitly marked ``lane_generated_unverified`` (a lane BTC
  input that has not been verified against the TSR regeneration assumptions).
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

import model_contracts as contracts

ROOT = Path(__file__).resolve().parents[1]
INSTANCES = ROOT.parent / "tsa-instances-consistent"
REGENERATION_CONTRACTS = {
    "tsa-02", "tsa-04", "tsa-10", "tsa-14", "tsa-15", "tsa-17", "tsa-20", "tsa-22",
    "tsa-25", "tsa-27", "tsa-30", "tsa-31", "tsa-38", "tsa-43",
}


def check_contract(slug: str) -> tuple[list[str], list[str]]:
    """Return ``(errors, warnings)`` for one instance."""

    errors: list[str] = []
    warnings: list[str] = []
    try:
        contract = contracts.load_contract(slug)
    except (FileNotFoundError, ValueError) as exc:
        return [str(exc)], warnings
    canonical = contract["canonical"]
    instance_root = INSTANCES / slug
    dataset = instance_root / str(canonical.get("dataset"))
    if not dataset.is_dir():
        errors.append(f"{slug}: canonical dataset missing: {dataset}")
    else:
        blocks = pd.read_parquet(dataset / "blocks.parquet")
        expected_blocks = canonical.get("blocks")
        if expected_blocks is not None and int(blocks["block_id"].nunique()) != int(expected_blocks):
            errors.append(
                f"{slug}: dataset block count {blocks['block_id'].nunique()} != contract {expected_blocks}"
            )
    for key in ("run", "summary", "profile", "targets"):
        value = canonical.get(key)
        if value and not (instance_root / str(value)).exists():
            errors.append(f"{slug}: canonical {key} missing: {value}")
    profile_path = instance_root / str(canonical.get("profile"))
    if profile_path.is_file():
        frame = pd.read_csv(profile_path)
        total = float(frame.iloc[:, 1].sum()) if frame.shape[1] > 1 else 0.0
        expected = float(canonical.get("profile_total_m3") or 0.0)
        if abs(total - expected) > max(1.0, expected * 1e-9):
            errors.append(f"{slug}: profile total {total} != contract {expected}")
    source = canonical.get("curve_bundle")
    kind = canonical.get("curve_bundle_kind")
    if source:
        source_path = contracts.resolve_source_path(str(source))
        if not source_path.exists():
            errors.append(f"{slug}: curve source missing: {source}")
        else:
            try:
                digest = contracts.source_digest(str(kind), source_path)
            except (FileNotFoundError, ValueError) as exc:
                errors.append(f"{slug}: {exc}")
            else:
                if digest != canonical.get("curve_bundle_sha256"):
                    errors.append(f"{slug}: curve source fingerprint changed from contract")
    if kind == "bundle":
        bundle_path = contracts.resolve_source_path(str(source))
        if bundle_path.is_dir() and (bundle_path / "au_table.csv").is_file():
            au = pd.read_csv(bundle_path / "au_table.csv")
            ids = sorted(int(v) for v in au["au_id"])
            if int(canonical.get("analysis_units", len(ids))) != len(ids):
                errors.append(
                    f"{slug}: analysis unit count {len(ids)} != contract {canonical.get('analysis_units')}"
                )
            expected_ids = canonical.get("analysis_unit_ids")
            if expected_ids and ids != sorted(int(v) for v in expected_ids):
                errors.append(f"{slug}: analysis unit IDs differ from contract")
    instance = json.loads((instance_root / "instance.json").read_text(encoding="utf-8"))
    ws4 = instance.get("ws4") or {}
    if ws4.get("dataset") != canonical.get("dataset"):
        errors.append(
            f"{slug}: instance dataset {ws4.get('dataset')} != contract {canonical.get('dataset')}"
        )
    if ws4.get("run") != canonical.get("run"):
        errors.append(f"{slug}: instance run {ws4.get('run')} != contract {canonical.get('run')}")
    curve_source = instance.get("curve_source") or {}
    source_path = curve_source.get("source_path")
    if source_path and str(source_path) != str(source):
        # Accept the logical portal path spelling of the same workspace file.
        left = str(source_path).replace(".portal-p17/", "fresh-tsa-portal/", 1)
        right = str(source).replace(".portal-p17/", "fresh-tsa-portal/", 1)
        if left != right:
            errors.append(f"{slug}: instance curve source {source_path} != contract {source}")
    status = str(contract.get("status") or "")
    if status == "lane_generated_unverified":
        errors.append(
            f"{slug}: curve source is a lane-generated BTC input not verified against the "
            "TSR regeneration assumptions"
        )
    declaration = canonical.get("regeneration_rebuild")
    if slug in REGENERATION_CONTRACTS and not isinstance(declaration, dict):
        errors.append(f"{slug}: contract is missing its regeneration_rebuild declaration")
    if isinstance(declaration, dict):
        if not str(declaration.get("builder") or "").startswith("build_tsa_"):
            errors.append(f"{slug}: regeneration_rebuild has no contract-declared builder")
        assumptions = declaration.get("assumptions_file")
        if not assumptions or not (ROOT / str(assumptions)).is_file():
            errors.append(f"{slug}: regeneration_rebuild assumptions file is missing: {assumptions}")
        if not declaration.get("caveats"):
            errors.append(f"{slug}: regeneration_rebuild must record its residual caveats")
        crosswalk = instance_root / "provenance" / "tsr_regeneration" / "crosswalk.json"
        if not crosswalk.is_file():
            errors.append(f"{slug}: missing regeneration crosswalk {crosswalk}")
        if str(canonical.get("source_label") or "").startswith("lane_"):
            errors.append(f"{slug}: contract still names a lane curve source")
    if slug == "tsa-03":
        if canonical.get("dataset") != "ws4/build/compiled-35au-gw":
            errors.append("tsa-03: canonical dataset must be compiled-35au-gw")
        if int(canonical.get("analysis_units") or 0) != 35:
            errors.append("tsa-03: canonical model must have 35 AUs")
        rules = canonical.get("curve_rules") or {}
        if float(rules.get("oaf1") or 0) != 0.95 or float(rules.get("oaf2") or 0) != 0.95:
            errors.append("tsa-03: OAF1/OAF2 must be 0.95/0.95 (5%/5%)")
        if (rules.get("genetic_worth") or {}) != {"Pli": 0.07, "Sx": 0.08}:
            errors.append("tsa-03: Table 27 genetic worth must be Pli 7%, Sx 8%")
    return errors, warnings


def main(argv: list[str] | None = None) -> int:
    """Check every TSA that has an instance directory."""

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--slug", default=None, help="check one TSA only")
    args = parser.parse_args(argv)
    errors: list[str] = []
    warnings: list[str] = []
    slugs = [args.slug] if args.slug else [
        path.name
        for path in sorted(INSTANCES.glob("tsa-*"))
        if (path / "instance.json").is_file() and path.name not in {"tsa-46", "tsa-47"}
    ]
    for slug in slugs:
        item_errors, item_warnings = check_contract(slug)
        errors.extend(item_errors)
        warnings.extend(item_warnings)
    print(f"contracts checked: {len(slugs)}")
    for warning in warnings:
        print(f"  warning: {warning}")
    for error in errors:
        print(f"  error: {error}")
    print(f"findings: {len(errors) + len(warnings)}")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
