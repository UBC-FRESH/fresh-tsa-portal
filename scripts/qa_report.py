#!/usr/bin/env python3
"""Build a QA and calibration report for every portal instance.

The report covers dataset validity, inventory size, standing volume, managed
land base, harvest level versus AAC, even-flow behaviour, and known data-quality
flags. It writes ``data/qa_report.json`` for the portal API and ``docs/QA.md``
for reviewers.
"""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
INSTANCES = Path(os.environ.get("TSA_INSTANCES_ROOT", ROOT / "instances"))
OUT_JSON = ROOT / "data" / "qa_report.json"
OUT_MD = ROOT / "docs" / "QA.md"


def _dataset(instance: dict[str, object], root: Path) -> Path | None:
    raw = str(instance.get("ws4", {}).get("dataset", ""))
    if not raw:
        return None
    path = Path(raw)
    if not path.is_absolute():
        path = root / path
    return path


def _validate(dataset: Path) -> tuple[bool, str]:
    result = subprocess.run(
        ["ws4", "validate", "--dataset", str(dataset)],
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=False,
    )
    return result.returncode == 0, result.stdout.strip()[-500:]


def _dataset_metrics(dataset: Path) -> dict[str, object]:
    blocks = pd.read_parquet(dataset / "blocks.parquet")
    fragments = pd.read_parquet(dataset / "fragments.parquet")
    tracks = pd.read_parquet(dataset / "tracks.parquet")
    names = tracks.set_index("track_id")["name"]
    fragment_track = fragments["track_id"].map(names)
    managed = fragment_track.str.contains("IFM(managed)", regex=False)
    total_area = float(blocks["area_ha"].sum())
    managed_area = float(fragments.loc[managed, "area_ha"].sum())
    return {
        "blocks": int(blocks["block_id"].nunique()),
        "fragments": len(fragments),
        "area_ha": round(total_area, 2),
        "managed_area_ha": round(managed_area, 2),
        "managed_fraction": round(managed_area / total_area, 4) if total_area else None,
        "tracks": len(tracks),
    }


def _schedule_metrics(instance: dict[str, object], root: Path) -> dict[str, object]:
    ws4 = instance.get("ws4", {})
    schedule_raw = str(ws4.get("schedule", ""))
    schedule = root / schedule_raw if schedule_raw else None
    result: dict[str, object] = {}
    if schedule and schedule.exists():
        frame = pd.read_csv(schedule)
        result["schedule_blocks"] = int(frame["block_id"].nunique())
        result["schedule_years"] = int(frame["offset"].max() + 1) if len(frame) else 0
    run_raw = str(ws4.get("run", ""))
    run = Path(run_raw)
    if not run.is_absolute():
        run = root / run
    accounts = run / "account_values.csv"
    if accounts.exists():
        frame = pd.read_csv(accounts)
        harvest = frame[frame["account"] == "product.HarvestedVolume.managed.Total.CC"]
        if harvest.empty:
            harvest = frame[
                frame["account"].str.contains("HarvestedVolume", regex=False)
                & frame["account"].str.contains(".Total.", regex=False)
                & frame["account"].str.endswith(".CC", na=False)
            ]
        standing = frame[
            frame["account"].isin(
                ["feature.Yield.managed.Total", "feature.Yield.unmanaged.Total"]
            )
        ]
        if not standing.empty:
            initial = float(standing.loc[standing["offset"] == -1, "value"].sum())
            final_offset = int(standing["offset"].max())
            final = float(standing.loc[standing["offset"] == final_offset, "value"].sum())
            result["initial_standing_m3"] = round(initial, 2)
            result["final_standing_m3"] = round(final, 2)
            result["standing_change_pct"] = (
                round((final - initial) / initial, 4) if initial else None
            )
        if not harvest.empty:
            annual = harvest.groupby("offset")["value"].sum()
            by_decade = annual.groupby(annual.index // 10).sum()
            result["harvest_m3"] = round(float(annual.sum()), 2)
            result["harvest_by_decade_m3"] = [round(float(v), 2) for v in by_decade]
            result["harvest_min_m3"] = round(float(by_decade.min()), 2) if len(by_decade) else 0
            result["harvest_max_m3"] = round(float(by_decade.max()), 2) if len(by_decade) else 0
            mean = float(by_decade.mean()) if len(by_decade) else 0
            result["harvest_cv"] = (
                round(float(by_decade.std(ddof=0) / mean), 4) if mean else None
            )
    return result


def _row(slug: str) -> dict[str, object]:
    root = INSTANCES / slug
    instance = json.loads((root / "instance.json").read_text(encoding="utf-8"))
    dataset = _dataset(instance, root)
    flags: list[str] = []
    row: dict[str, object] = {
        "slug": slug,
        "code": instance.get("tsa_code"),
        "name": instance.get("tsa_name"),
        "status": instance.get("model_status"),
        "aac_m3": instance.get("aac_m3"),
        "optimized": bool(instance.get("ws4", {}).get("optimized", False)),
        "dataset": str(dataset) if dataset else None,
    }
    if dataset is None or not (dataset / "manifest.json").exists():
        flags.append("missing dataset")
        row["flags"] = flags
        return row
    valid, message = _validate(dataset)
    row["valid"] = valid
    if not valid:
        flags.append("ws4 validate failed")
        row["validation_message"] = message
    try:
        metrics = _dataset_metrics(dataset)
        row.update(metrics)
    except Exception as error:  # noqa: BLE001 - report every broken instance
        flags.append(f"dataset read failed: {error}")
    standing = instance.get("ws4", {}).get("standing_volume_m3")
    row["standing_m3"] = standing
    area = float(row.get("area_ha") or 0)
    if standing and area:
        row["volume_per_ha"] = round(float(standing) / area, 1)
        if float(standing) / area > 1200:
            flags.append("standing volume > 1200 m3/ha")
        if float(standing) / area < 100:
            flags.append("standing volume < 100 m3/ha")
    row.update(_schedule_metrics(instance, root))
    summary_path = root / "ws4" / "schedule_summary.json"
    if summary_path.exists():
        schedule_payload = json.loads(summary_path.read_text(encoding="utf-8"))
        managed_area = schedule_payload.get("managed_area_ha")
        managed_standing = schedule_payload.get("initial_managed_standing_m3")
        if managed_area and managed_standing:
            managed_vpha = float(managed_standing) / float(managed_area)
            row["managed_volume_per_ha"] = round(managed_vpha, 1)
            if managed_vpha > 1500:
                flags.append("managed volume > 1500 m3/ha")
    aac = float(instance.get("aac_m3") or 0)
    harvest = float(row.get("harvest_m3") or 0)
    if aac and harvest:
        row["harvest_aac_ratio"] = round(harvest / (aac * 100), 3)
        if harvest / (aac * 100) < 0.5:
            flags.append("harvest < 50% of 100-year AAC")
        if harvest / (aac * 100) > 1.5:
            flags.append("harvest > 150% of 100-year AAC")
    if row.get("managed_fraction") in (0, None):
        flags.append("no managed THLB area")
    elif float(row["managed_fraction"]) > 0.95:
        flags.append("managed fraction > 95% (THLB may be missing)")
    if not row["optimized"]:
        flags.append("diagnostic/archive schedule, not optimized")
    if instance.get("ws4", {}).get("target_capped"):
        flags.append("AAC capped at the 70% inventory floor")
    change = row.get("standing_change_pct")
    if change is not None and float(change) < -0.75:
        flags.append("final standing inventory < 25% of initial")
    cv = row.get("harvest_cv")
    if cv is not None and cv > 0.25:
        flags.append("harvest variability > 25%")
    row["flags"] = flags
    return row


def main() -> int:
    rows = [_row(path.parent.name) for path in sorted(INSTANCES.glob("tsa-*/instance.json"))]
    payload = {
        "generated_from": str(INSTANCES),
        "instances": rows,
        "summary": {
            "instances": len(rows),
            "valid": sum(1 for row in rows if row.get("valid")),
            "optimized": sum(1 for row in rows if row.get("optimized")),
            "flagged": sum(1 for row in rows if row.get("flags")),
        },
    }
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    OUT_JSON.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    lines = [
        "# QA and calibration report",
        "",
        "Generated by `python scripts/qa_report.py`.",
        "",
        "## Summary",
        "",
        f"- Instances: **{payload['summary']['instances']}**",
        f"- Valid WS4 datasets: **{payload['summary']['valid']}**",
        f"- Optimized schedules: **{payload['summary']['optimized']}**",
        f"- Instances with flags: **{payload['summary']['flagged']}**",
        "",
        "## Instance metrics",
        "",
        "| TSA | Blocks | Area (ha) | Modelled managed (ha) | Standing (m3) | m3/ha | Harvest (m3) | Harvest/AAC | Flags |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---|",
    ]
    for row in rows:
        lines.append(
            "| {code} {name} | {blocks:,} | {area:,.0f} | {managed:,.0f} | {standing:,.0f} | "
            "{vpha:.0f} | {harvest:,.0f} | {ratio:.2f} | {flags} |".format(
                code=row.get("code"),
                name=row.get("name"),
                blocks=int(row.get("blocks") or 0),
                area=float(row.get("area_ha") or 0),
                managed=float(row.get("managed_area_ha") or 0),
                standing=float(row.get("standing_m3") or 0),
                vpha=float(row.get("volume_per_ha") or 0),
                harvest=float(row.get("harvest_m3") or 0),
                ratio=float(row.get("harvest_aac_ratio") or 0),
                flags="; ".join(row.get("flags") or []) or "—",
            )
        )
    lines += [
        "",
        "## Method notes",
        "",
        "- `m3/ha` uses the modelled fragment area, not the gross administrative TSA area.",
        "- `Harvest/AAC` compares modelled 100-year harvest with 100 × current AAC.",
        "- Archive-promoted instances retain their lab land-base assumptions and are flagged when no THLB split is present.",
        "- The Proxy THLB is a strategic land base, not an operational operability model.",
        "- Volume outliers and species proxies are flags for review, not calibration adjustments.",
        "- `AAC capped` means the current AAC exceeds the modelled 100-year even-flow capacity; the schedule uses the sustainable level.",
        "- `final standing inventory` compares year 99 with the initial inventory; a large decline indicates liquidation of old growth.",
        "",
    ]
    OUT_MD.write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {OUT_JSON} and {OUT_MD}")
    print(json.dumps(payload["summary"], indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
