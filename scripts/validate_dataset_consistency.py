#!/usr/bin/env python3
"""Check that every TSA dataset follows one schema and one vocabulary.

The portal's datasets come from four compilation lineages. A scenario written
for one instance has to run on all 37, so this validator states the single
contract and fails when an instance departs from it:

- the dataset manifest and its tables match the ws4 schema;
- track names follow one grammar, with the same token keys in the same order;
- feature labels fall inside the declared vocabulary;
- every account names an attribute the dataset actually carries;
- the instance declares where its curves came from;
- and no instance's vocabulary drifts from the others.

Usage:
    python scripts/validate_dataset_consistency.py
    python scripts/validate_dataset_consistency.py --json data/schema/dataset_consistency.json
"""

from __future__ import annotations

import argparse
import json
import os
import re
import sys
from fnmatch import fnmatch
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_INSTANCES = ROOT.parent / "tsa-instances-consistent"
DEFAULT_REPORT = ROOT / "data" / "schema" / "dataset_consistency.json"
DEFAULT_DOC = ROOT / "docs" / "DATASET_CONSISTENCY.md"

SCHEMA_VERSION = "0.1"
EXPECTED_TABLES: dict[str, tuple[str, ...]] = {
    "fragments": ("fragment_id", "block_id", "area_ha", "age", "track_id"),
    "blocks": ("block_id", "track_id", "offset", "area_ha"),
    "tracks": ("track_id", "name"),
    "strata": ("track_id", "offset", "next_age", "cycle"),
    "treatments": ("track_id", "begin", "end", "treatment", "new_track", "offset", "retain"),
    "curves": ("curve_id", "x", "y"),
    "features": ("track_id", "label", "curve_id"),
    "products": ("track_id", "treatment", "label", "curve_id"),
    "protoaccounts": ("group", "attribute", "account", "sum"),
    "accounts": ("group", "attribute", "account", "sum"),
    "groups": ("block_id", "group"),
    "messages": ("severity", "message"),
}
TRACK_TOKENS = ("AU", "IFM", "ORIGIN", "SILV_STATE", "RETENTION", "treatment")
FEATURE_TEMPLATES = (
    "feature.Area.managed",
    "feature.Area.unmanaged",
    "feature.Area.og1.*",
    "feature.Area.og1.total",
    "feature.Area.og2.*",
    "feature.Area.og2.total",
    "feature.SpeciesProp.managed.*",
    "feature.SpeciesProp.unmanaged.*",
    "feature.Yield.managed.*",
    "feature.Yield.unmanaged.*",
)
TOKEN_RE = re.compile(r"([A-Za-z_]+)\(")


def track_tokens(name: str) -> tuple[str, ...]:
    """Return the token keys a track name uses, in order.

    Parameters
    ----------
    name : str
        A track name such as ``AU(1)+IFM(managed)+...``.

    Returns
    -------
    tuple of str
        The token keys in the order they appear.
    """

    return tuple(TOKEN_RE.findall(name))


def feature_template(label: str) -> str | None:
    """Return the vocabulary template a feature label matches.

    Parameters
    ----------
    label : str
        A feature label.

    Returns
    -------
    str or None
        The matching template, or ``None`` when the label is outside the
        declared vocabulary.
    """

    for template in FEATURE_TEMPLATES:
        if fnmatch(label, template):
            return template
    return None


def check_dataset(dataset: Path) -> dict:
    """Check one compiled dataset against the single contract.

    Parameters
    ----------
    dataset : Path
        The compiled dataset directory.

    Returns
    -------
    dict
        ``violations`` (a list of strings) and ``vocabulary`` (the track token
        keys, feature templates and account groups the dataset uses).
    """

    import pandas as pd

    violations: list[str] = []
    vocabulary: dict[str, object] = {
        "track_tokens": [],
        "feature_templates": [],
        "account_groups": [],
    }

    manifest_path = dataset / "manifest.json"
    if not manifest_path.is_file():
        return {"violations": [f"no manifest at {dataset.name}/manifest.json"], "vocabulary": vocabulary}
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    if str(manifest.get("schema_version")) != SCHEMA_VERSION:
        violations.append(
            f"manifest schema_version {manifest.get('schema_version')!r} is not {SCHEMA_VERSION!r}"
        )
    declared = set(manifest.get("tables") or {})
    expected = set(EXPECTED_TABLES)
    if declared != expected:
        missing = sorted(expected - declared)
        extra = sorted(declared - expected)
        if missing:
            violations.append(f"manifest is missing tables: {missing}")
        if extra:
            violations.append(f"manifest carries unknown tables: {extra}")

    for table, columns in EXPECTED_TABLES.items():
        path = dataset / f"{table}.parquet"
        if not path.is_file():
            violations.append(f"table {table} is missing")
            continue
        frame = pd.read_parquet(path)
        actual = tuple(frame.columns)
        if actual != columns:
            violations.append(f"table {table} columns {list(actual)} are not {list(columns)}")

    tracks_path = dataset / "tracks.parquet"
    if tracks_path.is_file():
        names = pd.read_parquet(tracks_path)["name"].astype(str)
        token_sets = {track_tokens(name) for name in names}
        vocabulary["track_tokens"] = sorted({"|".join(tokens) for tokens in token_sets})
        for tokens in sorted(token_sets):
            if tokens != TRACK_TOKENS:
                violations.append(f"track grammar {list(tokens)} is not {list(TRACK_TOKENS)}")

    labels: set[str] = set()
    features_path = dataset / "features.parquet"
    if features_path.is_file():
        feature_labels = set(pd.read_parquet(features_path)["label"].astype(str))
        labels |= feature_labels
        templates = {feature_template(label) for label in feature_labels}
        vocabulary["feature_templates"] = sorted(t for t in templates if t)
        unknown = sorted(label for label in feature_labels if feature_template(label) is None)
        if unknown:
            violations.append(f"feature labels outside the vocabulary: {unknown[:5]}")

    products_path = dataset / "products.parquet"
    if products_path.is_file():
        labels |= set(pd.read_parquet(products_path)["label"].astype(str))

    accounts_path = dataset / "accounts.parquet"
    if accounts_path.is_file():
        accounts = pd.read_parquet(accounts_path)
        vocabulary["account_groups"] = sorted(set(accounts["group"].astype(str)))
        orphan = sorted(set(accounts["account"].astype(str)) - labels)
        if orphan:
            violations.append(f"accounts name attributes the dataset does not carry: {orphan[:5]}")

    return {"violations": violations, "vocabulary": vocabulary}


def check_instance(instance_root: Path) -> dict:
    """Check one instance and its dataset.

    Parameters
    ----------
    instance_root : Path
        The instance directory.

    Returns
    -------
    dict
        The slug, the dataset path, the violations and the vocabulary.
    """

    instance = json.loads((instance_root / "instance.json").read_text(encoding="utf-8"))
    slug = str(instance.get("slug") or instance_root.name)
    dataset_rel = str((instance.get("ws4") or {}).get("dataset") or "")
    dataset = instance_root / dataset_rel
    result = check_dataset(dataset)
    violations = list(result["violations"])
    if not dataset_rel:
        violations.append("the instance records no dataset")
    if not (instance.get("curve_source") or {}).get("type"):
        violations.append("the instance does not declare a curve source")
    return {
        "slug": slug,
        "dataset": dataset_rel,
        "violations": violations,
        "vocabulary": result["vocabulary"],
    }


def drift(rows: list[dict]) -> dict:
    """Return the vocabulary differences between instances.

    Parameters
    ----------
    rows : list of dict
        The per-instance results.

    Returns
    -------
    dict
        For each vocabulary dimension, the instances that differ from the most
        common value.
    """

    report: dict[str, dict] = {}
    for dimension in ("track_tokens", "feature_templates", "account_groups"):
        counts: dict[str, int] = {}
        per_instance: dict[str, str] = {}
        for row in rows:
            value = "|".join(row["vocabulary"].get(dimension) or [])
            per_instance[row["slug"]] = value
            counts[value] = counts.get(value, 0) + 1
        if not counts:
            continue
        common = max(counts, key=lambda key: counts[key])
        differing = sorted(slug for slug, value in per_instance.items() if value != common)
        report[dimension] = {
            "most_common": common.split("|") if common else [],
            "instances_differing": differing,
        }
    return report


def main() -> int:
    """Validate every instance dataset and write the report."""

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--instances", type=Path, default=None)
    parser.add_argument("--json", type=Path, default=DEFAULT_REPORT)
    parser.add_argument("--doc", type=Path, default=DEFAULT_DOC)
    args = parser.parse_args()

    instances = args.instances or Path(os.environ.get("TSA_INSTANCES_ROOT", DEFAULT_INSTANCES))
    rows = [check_instance(path.parent) for path in sorted(instances.glob("tsa-*/instance.json"))]
    rows = [row for row in rows if row["slug"]]
    report = {
        "instances": rows,
        "drift": drift(rows),
        "summary": {
            "instances": len(rows),
            "with_violations": sum(1 for row in rows if row["violations"]),
            "violations": sum(len(row["violations"]) for row in rows),
        },
    }
    args.json.parent.mkdir(parents=True, exist_ok=True)
    args.json.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")

    lines = [
        "# Dataset consistency",
        "",
        "Generated by `python scripts/validate_dataset_consistency.py`.",
        "",
        f"- Instances checked: **{report['summary']['instances']}**",
        f"- Instances with a violation: **{report['summary']['with_violations']}**",
        f"- Violations: **{report['summary']['violations']}**",
        "",
        "## Vocabulary drift",
        "",
    ]
    for dimension, detail in report["drift"].items():
        lines.append(
            f"- `{dimension}`: {len(detail['instances_differing'])} instances differ from the "
            f"most common value {detail['most_common']}"
        )
    lines += ["", "## Violations by instance", "", "| Instance | Dataset | Violations |", "|---|---|---|"]
    for row in rows:
        if row["violations"]:
            lines.append(f"| {row['slug']} | `{row['dataset']}` | {'; '.join(row['violations'])} |")
    args.doc.parent.mkdir(parents=True, exist_ok=True)
    args.doc.write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(f"instances checked: {report['summary']['instances']}")
    print(f"instances with a violation: {report['summary']['with_violations']}")
    print(f"violations: {report['summary']['violations']}")
    for dimension, detail in report["drift"].items():
        print(f"  {dimension}: {len(detail['instances_differing'])} instances differ")
    for row in rows:
        for violation in row["violations"]:
            print(f"  {row['slug']}: {violation}")
    print(f"wrote {args.json} and {args.doc}")
    return 1 if report["summary"]["violations"] else 0


if __name__ == "__main__":
    sys.exit(main())
