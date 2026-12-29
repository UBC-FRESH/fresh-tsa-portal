#!/usr/bin/env python3
"""Load and fingerprint the canonical model contract for one TSA.

Every managed-curve or dataset rebuild must follow the TSA's declared contract
in ``workflows/freshforge/model_contracts/<slug>.yaml``.  The contract records
the canonical dataset/run/targets, the source curve bundle or compiled dataset,
its content fingerprint, the analysis units, land base and profile total, and
any documented special rules (for example TSA 03's 35-AU OAF1 5% and Table 27
genetic worth).  There is no generic fallback curve source.
"""

from __future__ import annotations

import hashlib
from pathlib import Path

import yaml

PORTAL = Path(__file__).resolve().parents[1]
WORKSPACE = PORTAL.parent
CONTRACTS = PORTAL / "workflows" / "freshforge" / "model_contracts"


def _file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def source_digest(kind: str, path: Path) -> str:
    """Return the content fingerprint of a curve bundle or compiled dataset."""

    digest = hashlib.sha256()
    if kind == "bundle":
        names = ("au_table.csv", "curve_table.csv", "curve_points_table.csv")
    elif kind == "compiled_dataset":
        names = ("tracks.parquet", "products.parquet", "features.parquet", "curves.parquet")
    else:
        raise ValueError(f"unknown curve source kind: {kind}")
    for name in names:
        file = path / name
        if not file.is_file():
            raise FileNotFoundError(f"{path} has no {name}")
        digest.update(name.encode("utf-8"))
        digest.update(b"\0")
        digest.update(_file_sha256(file).encode("ascii"))
        digest.update(b"\n")
    return digest.hexdigest()


def contract_path(slug: str, contracts_dir: Path | None = None) -> Path:
    """Return the contract path for one TSA."""

    return (contracts_dir or CONTRACTS) / f"{slug}.yaml"


def load_contract(slug: str, contracts_dir: Path | None = None) -> dict:
    """Load one TSA contract, failing when it is missing or malformed."""

    path = contract_path(slug, contracts_dir)
    if not path.is_file():
        raise FileNotFoundError(f"no model contract for {slug}: {path}")
    payload = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
    if payload.get("slug") != slug or not isinstance(payload.get("canonical"), dict):
        raise ValueError(f"malformed model contract: {path}")
    return payload


def resolve_source_path(value: str, workspace: Path | None = None) -> Path:
    """Resolve a workspace-relative contract path."""

    base = workspace or WORKSPACE
    path = Path(value)
    return path if path.is_absolute() else base / path
