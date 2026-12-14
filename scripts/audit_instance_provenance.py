#!/usr/bin/env python3
"""Audit where each portal TSA instance came from.

This is a provenance gate, not a model build. It records three facts that the
portal must not guess about:

1. what geometry was used as the stand universe;
2. whether the yield-curve bundle has a documented source;
3. whether the instance is therefore usable as a validated base case.

The audit deliberately does not "fix" any instance. It writes a CSV and a
Markdown ledger, and ``--check`` exits non-zero while any non-screening
instance is still unvalidated.
"""

from __future__ import annotations

import argparse
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
INSTANCES = ROOT.parent / "tsa-instances-consistent"
OUT_CSV = ROOT / "data" / "tsr" / "instance_provenance_audit.csv"
OUT_MD = ROOT / "docs" / "INSTANCE_PROVENANCE.md"

PROVENANCE_MANIFEST = "provenance/instance_provenance.json"

CURVE_SOURCE_FILES = (
    "provenance/curve_source.json",
    "provenance/curve_provenance.json",
    "provenance/forestmodel_source.json",
    "provenance/model_input_bundle/manifest.json",
    "provenance/model_input_bundle/README.md",
)

CURVE_SOURCE_KEYS = (
    "curve_source",
    "curve_provenance",
    "model_input_bundle_source",
    "yield_source",
)


def _instance(slug: str) -> dict[str, object]:
    path = INSTANCES / slug / "instance.json"
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8"))


def _blocks(slug: str) -> tuple[int | None, float | None, float | None, int | None]:
    path = INSTANCES / slug / "ws4" / "build" / "compiled-reconstructed" / "blocks.parquet"
    if not path.exists():
        return None, None, None, None
    frame = pd.read_parquet(path)
    if "area_ha" not in frame:
        return len(frame), None, None, None
    area = pd.to_numeric(frame["area_ha"], errors="coerce").fillna(0.0)
    return len(frame), round(float(area.sum()), 1), round(float(area.max()), 1), int((area > 1000).sum())


def _classify(note: str) -> tuple[str, str]:
    """Return (universe_class, geometry_status)."""
    text = note.lower()
    if "the official polygons are the stand universe" in text:
        return "thlb_polygons_as_stands", "blocked"
    if "aac/mai" in text:
        return "aac_mai_synthetic", "screening"
    raw_positions = [
        position
        for position in (
            text.find("raw 2025"),
            text.find("raw-vri"),
            text.find("vri stands"),
        )
        if position >= 0
    ]
    raw_position = min(raw_positions) if raw_positions else -1
    grid_position = text.find("grid")
    if raw_position >= 0 and (grid_position < 0 or raw_position < grid_position):
        return "raw_vri_stands", "review"
    if grid_position >= 0:
        return "spatial_grid_synthetic", "synthetic"
    if "official" in text and (
        "stand-level" in text or "single-polygon" in text or "thlb" in text
    ):
        return "official_polygons_nearest_centroid", "blocked"
    return "unclassified", "review"


def _provenance_manifest(slug: str) -> dict[str, object]:
    """Return an explicit provenance manifest when the instance provides one."""
    path = INSTANCES / slug / PROVENANCE_MANIFEST
    if not path.is_file():
        return {}
    try:
        payload = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}
    return payload if isinstance(payload, dict) else {}


def _curve_source_documented(slug: str, instance: dict[str, object]) -> bool:
    if any(key in instance for key in CURVE_SOURCE_KEYS):
        return True
    base = INSTANCES / slug
    return any((base / relative).is_file() for relative in CURVE_SOURCE_FILES)


def _base_case_status(
    *,
    model_status: str,
    universe_class: str,
    geometry_status: str,
    curve_documented: bool,
) -> str:
    if model_status == "screening" or universe_class == "aac_mai_synthetic":
        return "screening_only"
    if not curve_documented:
        return "blocked_unprovenanced_curves"
    if geometry_status == "blocked":
        return "blocked_geometry"
    if geometry_status in {"review", "synthetic"}:
        return "review"
    return "validated"


def build_audit() -> pd.DataFrame:
    rows = []
    for directory in sorted(INSTANCES.glob("tsa-*")):
        slug = directory.name
        instance = _instance(slug)
        note = str(instance.get("model_note") or "")
        universe_class, geometry_status = _classify(note)
        blocks, area_ha, max_block_ha, blocks_gt_1000 = _blocks(slug)
        curve_documented = _curve_source_documented(slug, instance)
        model_status = str(instance.get("model_status") or "unknown")
        manifest = _provenance_manifest(slug)
        if manifest:
            universe_class = str(
                manifest.get("stand_universe_class", universe_class)
            )
            geometry_status = str(manifest.get("geometry_status", geometry_status))
            curve_documented = bool(
                manifest.get("curve_source_documented", curve_documented)
            )
        status = _base_case_status(
            model_status=model_status,
            universe_class=universe_class,
            geometry_status=geometry_status,
            curve_documented=curve_documented,
        )
        if manifest.get("base_case_status"):
            status = str(manifest["base_case_status"])
        quality_tier = str(manifest.get("quality_tier") or "")
        # Only the TSA 07-standard BTC build counts as a validated TSR
        # reproduction. Bridge-curve models remain review even when their
        # narrow base-case harvest profile is feasible.
        if status == "validated" and quality_tier != "tsr_faithful":
            status = "review"
        reasons = []
        if quality_tier and quality_tier != "tsr_faithful":
            reasons.append(f"quality tier is {quality_tier}, not tsr_faithful")
        if geometry_status == "blocked":
            reasons.append("stand universe built from land-base/official polygons, not AFLB/VRI stands")
        elif geometry_status == "synthetic":
            reasons.append("stand universe is a synthetic grid, not VRI stands")
        elif universe_class == "aac_mai_synthetic":
            reasons.append("stand universe is an AAC/MAI-derived synthetic surface")
        if not curve_documented:
            reasons.append("no documented yield-curve source manifest")
        rows.append(
            {
                "slug": slug,
                "tsa_code": instance.get("tsa_code"),
                "tsa_name": instance.get("tsa_name"),
                "model_status": model_status,
                "blocks": blocks,
                "area_ha": area_ha,
                "max_block_ha": max_block_ha,
                "blocks_gt_1000_ha": blocks_gt_1000,
                "universe_class": universe_class,
                "geometry_status": geometry_status,
                "curve_source_documented": curve_documented,
                "quality_tier": quality_tier or None,
                "base_case_status": status,
                "disposition": str(manifest.get("disposition") or ""),
                "disposition_reason": str(manifest.get("disposition_reason") or ""),
                "reason": str(manifest.get("reason"))
                if manifest.get("reason")
                else ("; ".join(reasons) if reasons else "validated provenance recorded"),
                "model_note": note,
            }
        )
    return pd.DataFrame(rows)


def write_markdown(frame: pd.DataFrame) -> None:
    counts_geometry = frame["geometry_status"].value_counts().to_dict()
    counts_status = frame["base_case_status"].value_counts().to_dict()
    documented = int(frame["curve_source_documented"].sum())
    validated = int((frame["base_case_status"] == "validated").sum())
    dispositioned = int(
        (
            (frame["base_case_status"] == "review")
            & (frame["disposition"].fillna("").astype(str).str.len() > 0)
        ).sum()
    )
    lines = [
        "# TSA instance provenance audit",
        "",
        "Generated by `python scripts/audit_instance_provenance.py`.",
        "This is the current provenance ledger. It does not claim that any",
        "instance is a validated reproduction of its TSR base case.",
        "",
        "## Summary",
        "",
        f"- Instances audited: **{len(frame)}**",
        f"- Documented curve-source manifests: **{documented}**",
        f"- Base cases validated: **{validated}**",
        f"- Review instances explicitly dispositioned: **{dispositioned}**",
        "",
        "Geometry status:",
        "",
        "| Status | Instances |",
        "|---|---:|",
    ]
    for key, value in sorted(counts_geometry.items()):
        lines.append(f"| `{key}` | {value} |")
    lines += [
        "",
        "Base-case status:",
        "",
        "| Status | Instances |",
        "|---|---:|",
    ]
    for key, value in sorted(counts_status.items()):
        lines.append(f"| `{key}` | {value} |")
    lines += [
        "",
        "A `blocked` geometry means the stand universe was built from a",
        "land-base/official polygon layer rather than the AFLB/VRI stand",
        "universe. A `review` geometry means VRI stands were used but the",
        "curve provenance still has to be checked. `synthetic` means a grid or",
        "AAC/MAI surface, not VRI stands.",
        "",
        "A non-zero `max_block_ha` above a few hundred hectares is a warning:",
        "a VRI stand is a homogeneous management unit, not a land-base polygon.",
        "",
        "## Instance ledger",
        "",
        "| TSA | Name | Blocks | Area ha | Max block ha | >1,000 ha | Universe | Geometry | Curve source | Base case | Disposition |",
        "|---|---|---:|---:|---:|---:|---|---|---|---|---|",
    ]
    for row in frame.itertuples(index=False):
        disposition = getattr(row, "disposition", "") or "—"
        lines.append(
            f"| {row.slug} | {row.tsa_name or '—'} | {row.blocks if pd.notna(row.blocks) else '—'} | "
            f"{row.area_ha if pd.notna(row.area_ha) else '—'} | "
            f"{row.max_block_ha if pd.notna(row.max_block_ha) else '—'} | "
            f"{row.blocks_gt_1000_ha if pd.notna(row.blocks_gt_1000_ha) else '—'} | "
            f"{row.universe_class} | {row.geometry_status} | "
            f"{'documented' if row.curve_source_documented else 'missing'} | "
            f"{row.base_case_status} | {disposition} |"
        )
    lines += [
        "",
        "## Unblock protocol",
        "",
        "1. Build the stand universe from the validated FEMIC AFLB/forested",
        "   resultant and VRI stands, not from THLB land-base polygons.",
        "2. Record the source of every yield curve (legacy model package,",
        "   VDYP/TIPSY inputs, bundle assembly command, and checksum).",
        "3. Add per-block and per-hectare sanity checks before a bundle is",
        "   accepted: block area, volume per hectare, and curve uniqueness.",
        "4. Rerun the base-case targets only after the geometry and curve",
        "   provenance gates pass.",
        "",
        "Until then, the portal may serve these instances for inspection, but",
        "they must not be described as validated TSR base-case reproductions.",
    ]
    OUT_MD.parent.mkdir(parents=True, exist_ok=True)
    OUT_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--check",
        action="store_true",
        help="Exit non-zero while any non-screening instance is unvalidated without an explicit disposition.",
    )
    args = parser.parse_args(argv)
    frame = build_audit()
    OUT_CSV.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(OUT_CSV, index=False)
    write_markdown(frame)
    print(frame[["slug", "universe_class", "geometry_status", "base_case_status"]].to_string(index=False))
    print(f"wrote {OUT_CSV.relative_to(ROOT)}")
    print(f"wrote {OUT_MD.relative_to(ROOT)}")
    unvalidated = frame[
        ~frame["base_case_status"].isin(["validated", "screening_only"])
    ]
    pending = unvalidated[
        unvalidated["disposition"].fillna("").astype(str).str.len() == 0
    ]
    if args.check and not pending.empty:
        print(
            f"PROVENANCE GATE: {len(pending)} instance(s) are not validated "
            "and have no disposition"
        )
        return 1
    if args.check and not unvalidated.empty:
        validated = int((frame["base_case_status"] == "validated").sum())
        print(
            f"PROVENANCE GATE: {len(unvalidated)} review instance(s) "
            f"explicitly dispositioned; {validated} validated"
        )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
