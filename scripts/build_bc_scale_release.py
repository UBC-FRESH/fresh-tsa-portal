#!/usr/bin/env python3
"""Build the versioned BC-scale TSA release bundle.

The bundle is lightweight: it pins every validated instance by path, git commit
and checksum, records the provenance gate report, and writes the provincial
rollup. The compiled datasets stay in ``tsa-instances-consistent``; the release
manifest is enough to reproduce and audit them.

Stock metrics are computed by simulating each instance's base-case schedule with
``ws4 simulate``. Pass ``--skip-simulate`` for a fast metadata-only rebuild.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from datetime import UTC, datetime
from pathlib import Path

import pandas as pd

PORTAL = Path(__file__).resolve().parents[1]
ROOT = PORTAL.parent
DEFAULT_INSTANCES = ROOT / "tsa-instances-consistent"
AUDIT = PORTAL / "data" / "tsr" / "instance_provenance_audit.csv"
PERIOD_YEARS = 10
PERIODS = 20
HORIZON_YEARS = PERIOD_YEARS * PERIODS

SMALL_FILES = {
    "instance": "instance.json",
    "provenance": "provenance/instance_provenance.json",
    "validation": "provenance/dataset_validation.txt",
}


def dataset_digest(dataset: Path) -> str | None:
    """Return a content digest over a compiled dataset's tables.

    Parameters
    ----------
    dataset : Path
        The compiled dataset directory.

    Returns
    -------
    str or None
        A digest over the sorted table names and their file digests, or ``None``
        when the directory holds no tables.
    """

    tables = sorted(dataset.glob("*.parquet"))
    if not tables:
        return None
    digest = hashlib.sha256()
    for table in tables:
        digest.update(table.name.encode("utf-8"))
        digest.update(sha256_file(table).encode("utf-8"))
    return digest.hexdigest()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def git_commit(path: Path) -> str | None:
    result = subprocess.run(
        ["git", "rev-parse", "HEAD"],
        cwd=path,
        capture_output=True,
        text=True,
        check=False,
    )
    return result.stdout.strip() or None if result.returncode == 0 else None


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def profile_total_m3(instance_root: Path) -> float:
    path = instance_root / "ws4" / "targets" / "base_case_profile.csv"
    if not path.is_file():
        return 0.0
    frame = pd.read_csv(path)
    if "annual_m3" not in frame.columns:
        return 0.0
    return float(frame["annual_m3"].sum())


def simulate_stock(dataset: Path, schedule: Path, workdir: Path) -> dict[str, float] | None:
    out = workdir / "sim"
    if out.exists():
        shutil.rmtree(out)
    result = subprocess.run(
        [
            "ws4",
            "simulate",
            "--dataset",
            str(dataset),
            "--schedule",
            str(schedule),
            "--years",
            str(HORIZON_YEARS),
            "--out",
            str(out),
        ],
        capture_output=True,
        text=True,
        check=False,
    )
    values = out / "account_values.csv"
    if result.returncode != 0 or not values.is_file():
        return None
    frame = pd.read_csv(values)
    series = (
        frame[frame["account"] == "feature.Yield.managed.Total"]
        .groupby("offset")["value"]
        .sum()
        .sort_index()
    )
    if series.empty:
        return None
    initial = float(series.get(-1, series.iloc[0]))
    final = float(series.loc[HORIZON_YEARS - 1]) if HORIZON_YEARS - 1 in series.index else float(series.iloc[-1])
    minimum = float(series.min())
    harvest = (
        frame[frame["account"] == "product.HarvestedVolume.managed.Total.CC"]
        .groupby("offset")["value"]
        .sum()
        .sum()
    )
    return {
        "initial_managed_stock_m3": round(initial, 3),
        "ending_managed_stock_m3": round(final, 3),
        "minimum_managed_stock_m3": round(minimum, 3),
        "simulated_harvest_m3": round(float(harvest), 3),
    }


def build_screening_instances(instances_root: Path) -> tuple[list[dict], list[str]]:
    """Build release records for the two screening-only GBR instances."""
    audit = pd.read_csv(AUDIT)
    rows: list[dict] = []
    problems: list[str] = []
    for _, audit_row in audit[audit["base_case_status"] == "screening_only"].iterrows():
        slug = str(audit_row["slug"])
        root = instances_root / slug
        instance = read_json(root / "instance.json")
        plan = instance.get("screening_tactical_plan") or {}
        if not plan:
            problems.append(f"{slug}: no screening_tactical_plan in instance.json")
            continue
        reconstruction_path = root / "provenance" / "spatial_thlb_reconstruction.json"
        reconstruction = read_json(reconstruction_path) if reconstruction_path.is_file() else {}
        plan_path = root / str(plan.get("plan_summary") or "")
        route_path = root / str(plan.get("route_summary") or "")
        compiled_manifest = root / "ws4" / "build" / "compiled-spatial" / "manifest.json"
        geometry_path = root / "ws4" / "geometry" / "blocks.geojson"
        for path in (plan_path, route_path, compiled_manifest, geometry_path, reconstruction_path):
            if not path.is_file():
                problems.append(f"{slug}: missing screening artifact {path.relative_to(root)}")
        plan_summary = read_json(plan_path) if plan_path.is_file() else {}
        route = read_json(route_path) if route_path.is_file() else {}
        checksums = {}
        for key, path in {
            "instance": root / "instance.json",
            "provenance": root / "provenance" / "instance_provenance.json",
            "spatial_thlb_reconstruction": reconstruction_path,
            "plan_summary": plan_path,
            "route_summary": route_path,
            "compiled_spatial_manifest": compiled_manifest,
            "geometry": geometry_path,
            "surface": root / "ws4" / "surface.geojson",
        }.items():
            if path.is_file():
                checksums[key] = sha256_file(path)
        rows.append({
            "slug": slug,
            "tsa_code": str(audit_row["tsa_code"]).zfill(2),
            "tsa_name": str(audit_row["tsa_name"]),
            "status": "screening_only",
            "aac_m3_per_year": float(instance.get("aac_m3") or 0),
            "aflb_ha": float((reconstruction.get("thlb") or {}).get("aflb_ha") or 0),
            "thlb_target_ha": float(plan.get("thlb_target_ha") or 0),
            "thlb_achieved_ha": float(plan.get("thlb_achieved_ha") or 0),
            "blocks": int(instance.get("grid", {}).get("blocks") or 0),
            "managed_blocks": int((reconstruction.get("thlb") or {}).get("factor_gt0_blocks") or 0),
            "geometry_coverage_pct": float(plan.get("geometry_coverage_pct") or 0),
            "plan_total_m3": float(plan_summary.get("production_total", {}).get("sawlog") or 0),
            "plan_annual_m3": float(plan_summary.get("production_total", {}).get("sawlog") or 0) / 10.0,
            "objective_cad": float(plan_summary.get("objective_cad") or 0),
            "termination": plan_summary.get("termination_condition"),
            "candidate_blocks": int(route.get("blocks") or 0),
            "component_bridges": int(route.get("component_bridges") or 0),
            "bridge_km_total": float(route.get("bridge_km_total") or 0),
            "spur_km_total": float(route.get("spur_km_total") or 0),
            "transport_share_pct": float(plan.get("transport_share_pct") or 0),
            "plan_summary": str(plan.get("plan_summary")),
            "route_summary": str(plan.get("route_summary")),
            "spatial_thlb_reconstruction": str(plan.get("spatial_thlb_reconstruction")),
            "compiled_dataset": str(plan.get("compiled_dataset")),
            "checksums": checksums,
        })
        if plan_summary.get("termination_condition") != "optimal":
            problems.append(f"{slug}: screening plan is not optimal")
        if rows[-1]["thlb_target_ha"] and abs(rows[-1]["thlb_target_ha"] - rows[-1]["thlb_achieved_ha"]) > 0.01:
            problems.append(f"{slug}: screening THLB target/achieved mismatch")
    return rows, problems


def load_previous_stock(path: Path) -> dict[str, dict]:
    if not path.is_file():
        return {}
    frame = pd.read_csv(path)
    keys = [
        "initial_managed_stock_m3",
        "ending_managed_stock_m3",
        "minimum_managed_stock_m3",
        "simulated_harvest_m3",
        "simulated_m3_per_year",
        "over_schedule_ratio",
    ]
    return {
        str(row.slug): {key: getattr(row, key, None) for key in keys}
        for row in frame.itertuples(index=False)
    }


def build_instances(
    instances_root: Path,
    simulate: bool,
    jobs: int = 4,
    previous_stock: dict[str, dict] | None = None,
) -> tuple[list[dict], list[str]]:
    audit = pd.read_csv(AUDIT)
    validated = audit[audit["base_case_status"] == "validated"].sort_values("tsa_code")
    rows: list[dict] = []
    problems: list[str] = []
    pending: list[tuple[int, Path, Path]] = []
    empty_stock = {
        "initial_managed_stock_m3": None,
        "ending_managed_stock_m3": None,
        "minimum_managed_stock_m3": None,
        "simulated_harvest_m3": None,
    }
    with tempfile.TemporaryDirectory(prefix="bc-scale-release-") as tmp:
        workdir = Path(tmp)
        for _, audit_row in validated.iterrows():
            slug = str(audit_row["slug"])
            instance_root = instances_root / slug
            instance = read_json(instance_root / "instance.json")
            run_path = instance.get("ws4", {}).get("run")
            if not run_path:
                problems.append(f"{slug}: no ws4 run recorded")
                continue
            run_dir = instance_root / run_path
            summary_path = run_dir / "summary.json"
            schedule_path = run_dir / "schedule.csv"
            if not summary_path.is_file() or not schedule_path.is_file():
                problems.append(f"{slug}: missing run summary or schedule in {run_path}")
                continue
            summary = read_json(summary_path)
            land_base = instance.get("reconstructed_land_base", {})
            instance_ws4 = instance.get("ws4", {})
            dataset_rel = str(instance_ws4.get("dataset") or "ws4/build/compiled-reconstructed")
            dataset_path = instance_root / dataset_rel
            if not dataset_path.is_dir():
                problems.append(f"{slug}: pinned dataset {dataset_rel} is missing")
            dataset_sha = dataset_digest(dataset_path)
            scheduled_total = float(
                summary.get("scheduled_total_m3") or instance_ws4.get("scheduled_volume_m3") or 0
            )
            target_total = float(summary.get("profile_total_m3") or profile_total_m3(instance_root))
            feasible = bool(summary.get("feasible")) or summary.get("verified_objective") == 0.0
            checksums = {
                key: sha256_file(instance_root / rel)
                for key, rel in SMALL_FILES.items()
                if (instance_root / rel).is_file()
            }
            row = {
                "slug": slug,
                "tsa_code": str(audit_row["tsa_code"]).zfill(2),
                "tsa_name": str(audit_row["tsa_name"]),
                "aac_m3_per_year": float(instance.get("aac_m3") or 0),
                "aflb_ha": float(land_base.get("aflb_ha") or 0),
                "thlb_ha": float(land_base.get("thlb_ha") or 0),
                "blocks": int(audit_row["blocks"]),
                "dataset": f"{slug}/{dataset_rel}",
                "dataset_sha256": dataset_sha,
                "run": str(run_path),
                "base_case_target_m3": target_total,
                "base_case_scheduled_m3": scheduled_total,
                "base_case_m3_per_year": round(scheduled_total / HORIZON_YEARS, 3),
                "feasible": feasible,
                "simulated_harvest_m3": None,
                "simulated_m3_per_year": None,
                "over_schedule_ratio": None,
                **empty_stock,
                "ndy_stock": instance_ws4.get("ndy_stock"),
                "checksums": checksums,
            }
            if not row["feasible"]:
                problems.append(f"{slug}: base case is not feasible")
            if not simulate and previous_stock and slug in previous_stock:
                row.update(previous_stock[slug])
            rows.append(row)
            if simulate:
                pending.append((len(rows) - 1, dataset_path, schedule_path))
        if pending:
            from concurrent.futures import ThreadPoolExecutor

            def run(item: tuple[int, Path, Path]) -> tuple[int, dict | None]:
                index, dataset, schedule = item
                slug = rows[index]["slug"]
                return index, simulate_stock(dataset, schedule, workdir / slug)

            with ThreadPoolExecutor(max_workers=max(1, jobs)) as pool:
                for index, stock in pool.map(run, pending):
                    if stock:
                        rows[index].update(stock)
                        simulated = stock.get("simulated_harvest_m3") or 0
                        scheduled = rows[index]["base_case_scheduled_m3"]
                        rows[index]["simulated_m3_per_year"] = round(
                            simulated / HORIZON_YEARS, 3
                        )
                        rows[index]["over_schedule_ratio"] = (
                            round(simulated / scheduled, 6) if scheduled else None
                        )
                    else:
                        problems.append(f"{rows[index]['slug']}: stock simulation failed")
    return rows, problems


def provincial_summary(rows: list[dict]) -> dict:
    aac = sum(row["aac_m3_per_year"] for row in rows)
    aflb = sum(row["aflb_ha"] for row in rows)
    thlb = sum(row["thlb_ha"] for row in rows)
    scheduled = sum(row["base_case_scheduled_m3"] for row in rows)
    target = sum(row["base_case_target_m3"] for row in rows)
    initial = sum(row["initial_managed_stock_m3"] or 0 for row in rows)
    ending = sum(row["ending_managed_stock_m3"] or 0 for row in rows)
    minimum = sum(row["minimum_managed_stock_m3"] or 0 for row in rows)
    simulated = sum(row["simulated_harvest_m3"] or 0 for row in rows)
    over = [
        row
        for row in rows
        if (row.get("over_schedule_ratio") or 1.0) > 1.1
    ]
    return {
        "tsa_count": len(rows),
        "aac_total_m3_per_year": round(aac, 3),
        "aflb_total_ha": round(aflb, 3),
        "thlb_total_ha": round(thlb, 3),
        "thlb_share": round(thlb / aflb, 6) if aflb else None,
        "base_case_target_total_m3": round(target, 3),
        "base_case_scheduled_total_m3": round(scheduled, 3),
        "base_case_mean_m3_per_year": round(scheduled / HORIZON_YEARS, 3),
        "scheduled_to_aac_ratio": round(scheduled / HORIZON_YEARS / aac, 6) if aac else None,
        "initial_managed_stock_m3": round(initial, 3),
        "ending_managed_stock_m3": round(ending, 3),
        "minimum_managed_stock_m3": round(minimum, 3),
        "simulated_harvest_m3": round(simulated, 3),
        "simulated_mean_m3_per_year": round(simulated / HORIZON_YEARS, 3),
        "simulated_to_aac_ratio": round(simulated / HORIZON_YEARS / aac, 6) if aac else None,
        "over_scheduled_instances": len(over),
        "max_over_schedule_ratio": round(
            max((row.get("over_schedule_ratio") or 1.0) for row in rows), 6
        ),
        "initial_stock_per_managed_ha": round(initial / thlb, 3) if thlb else None,
        "all_feasible": all(row["feasible"] for row in rows),
        "stock_simulated": all(row["initial_managed_stock_m3"] is not None for row in rows),
    }


def fmt_int(value: float | None) -> str:
    return f"{round(value):,}" if value is not None else "n/a"


def fmt_m3(value: float | None) -> str:
    if value is None:
        return "n/a"
    return f"{value / 1e6:,.2f}M"


def write_csv(path: Path, rows: list[dict]) -> None:
    fields = [
        "slug",
        "tsa_code",
        "tsa_name",
        "aac_m3_per_year",
        "aflb_ha",
        "thlb_ha",
        "blocks",
        "base_case_target_m3",
        "base_case_scheduled_m3",
        "base_case_m3_per_year",
        "feasible",
        "initial_managed_stock_m3",
        "ending_managed_stock_m3",
        "minimum_managed_stock_m3",
        "simulated_harvest_m3",
        "over_schedule_ratio",
        "run",
        "ndy_window",
        "ndy_targets_met",
        "ndy_final_over_initial",
    ]
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        for row in rows:
            record = {key: row.get(key) for key in fields}
            scenario = row.get("ndy_stock") or {}
            window = scenario.get("ndy_window_periods") or []
            record["ndy_window"] = (
                f"p{window[0]}-{window[1]}" if len(window) == 2 else ""
            )
            record["ndy_targets_met"] = (
                f"{scenario.get('ndy_met')}/{scenario.get('ndy_rows')}" if scenario else ""
            )
            record["ndy_final_over_initial"] = scenario.get("final_over_initial")
            writer.writerow(record)


def write_screening_csv(path: Path, rows: list[dict]) -> None:
    fields = [
        "slug",
        "tsa_code",
        "tsa_name",
        "status",
        "aac_m3_per_year",
        "aflb_ha",
        "thlb_target_ha",
        "thlb_achieved_ha",
        "blocks",
        "managed_blocks",
        "geometry_coverage_pct",
        "plan_total_m3",
        "plan_annual_m3",
        "objective_cad",
        "termination",
        "candidate_blocks",
        "component_bridges",
        "bridge_km_total",
        "spur_km_total",
        "transport_share_pct",
        "plan_summary",
        "route_summary",
        "spatial_thlb_reconstruction",
        "compiled_dataset",
    ]
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({key: row.get(key) for key in fields})


def write_summary_md(path: Path, release: str, summary: dict, rows: list[dict]) -> None:
    lines = [
        f"# {release} provincial summary",
        "",
        "Generated by `scripts/build_bc_scale_release.py`.",
        "",
        "## Totals",
        "",
        "| Metric | Value |",
        "|---|---:|",
        f"| Validated TSAs | {summary['tsa_count']} |",
        f"| AAC total | {fmt_int(summary['aac_total_m3_per_year'])} m3/yr |",
        f"| AFLB | {fmt_int(summary['aflb_total_ha'])} ha |",
        f"| THLB | {fmt_int(summary['thlb_total_ha'])} ha |",
        f"| THLB share | {summary['thlb_share'] * 100:.1f}% |" if summary["thlb_share"] else "| THLB share | n/a |",
        f"| Base-case target (200 y) | {fmt_m3(summary['base_case_target_total_m3'])} m3 |",
        f"| Base-case scheduled (200 y) | {fmt_m3(summary['base_case_scheduled_total_m3'])} m3 |",
        f"| Base-case scheduled mean | {fmt_int(summary['base_case_mean_m3_per_year'])} m3/yr |",
        f"| Simulated harvest (200 y) | {fmt_m3(summary['simulated_harvest_m3'])} m3 |",
        f"| Simulated mean | {fmt_int(summary['simulated_mean_m3_per_year'])} m3/yr |",
        f"| Scheduled / AAC | {summary['scheduled_to_aac_ratio']:.3f} |" if summary["scheduled_to_aac_ratio"] else "| Scheduled / AAC | n/a |",
        f"| Simulated / AAC | {summary['simulated_to_aac_ratio']:.3f} |" if summary["simulated_to_aac_ratio"] else "| Simulated / AAC | n/a |",
        f"| Over-scheduled instances (>1.1x) | {summary['over_scheduled_instances']} |",
        f"| Initial managed stock | {fmt_m3(summary['initial_managed_stock_m3'])} m3 |",
        f"| Ending managed stock (year 200) | {fmt_m3(summary['ending_managed_stock_m3'])} m3 |",
        f"| Minimum managed stock | {fmt_m3(summary['minimum_managed_stock_m3'])} m3 |",
        f"| Initial stock per managed ha | {summary['initial_stock_per_managed_ha']:.1f} m3/ha |" if summary["initial_stock_per_managed_ha"] else "| Initial stock per managed ha | n/a |",
        "",
        "## Instances",
        "",
        "| TSA | Name | AAC m3/yr | AFLB ha | THLB ha | Scheduled m3 | Stock m3 |",
        "|---|---|---:|---:|---:|---:|---:|",
    ]
    for row in rows:
        lines.append(
            f"| {row['tsa_code']} | {row['tsa_name']} | {fmt_int(row['aac_m3_per_year'])} | "
            f"{fmt_int(row['aflb_ha'])} | {fmt_int(row['thlb_ha'])} | "
            f"{fmt_m3(row['base_case_scheduled_m3'])} | {fmt_m3(row['initial_managed_stock_m3'])} |"
        )
    lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


def write_readme(
    path: Path,
    release: str,
    manifest: dict,
    summary: dict,
    screening_rows: list[dict],
) -> None:
    lines = [
        f"# {release}",
        "",
        f"Generated {manifest['generated_utc']} from the validated BC-scale TSA set.",
        "",
        "## Release contents",
        "",
        "- `release_manifest.json` — pinned instance list, git commits and file checksums.",
        "- `validated_instances.csv` — one row per validated TSA.",
        "- `provincial_summary.json` / `.md` — provincial rollup.",
        "- `screening_instances.csv` — the two GBR spatial screening plans and their pinned artifacts.",
        "- `gate_report.txt` — `make check-provenance` output.",
        "- `SHA256SUMS` — checksums for the release files.",
        "",
        "## Gate",
        "",
        f"- validated: **{manifest['counts']['validated']}**",
        f"- review: **{manifest['counts']['review']}**",
        f"- screening-only: **{manifest['counts']['screening_only']}**",
        f"- gate passed: **{manifest['gate']['passed']}**",
        f"- stock metrics: **{manifest.get('stock_source', 'unknown')}**",
        "",
        "## Provincial totals",
        "",
        f"- AAC: **{fmt_int(summary['aac_total_m3_per_year'])} m3/yr**",
        f"- AFLB: **{fmt_int(summary['aflb_total_ha'])} ha**",
        f"- THLB: **{fmt_int(summary['thlb_total_ha'])} ha**",
        f"- base-case target mean: **{fmt_int(summary['base_case_mean_m3_per_year'])} m3/yr**",
        f"- simulated harvest mean: **{fmt_int(summary['simulated_mean_m3_per_year'])} m3/yr**",
        f"- over-scheduled instances (>1.1x): **{summary['over_scheduled_instances']}**",
        f"- initial managed stock: **{fmt_m3(summary['initial_managed_stock_m3'])} m3**",
        f"- ending managed stock: **{fmt_m3(summary['ending_managed_stock_m3'])} m3**",
        "",
        "## Verify",
        "",
        "```bash",
        "python scripts/verify_bc_scale_release.py --release releases/" + release,
        "```",
        "",
        "The verifier re-checks the gate report, counts, feasibility flags, instance",
        "file checksums and the release `SHA256SUMS`.",
        "",
        "## Screening-only GBR instances",
        "",
        "The two Great Bear Rainforest instances are included as screening-only",
        "spatial THLB plans. They are pinned in `screening_instances.csv` with",
        "plan/route/geometry checksums and are excluded from the validated totals.",
        "",
        "| TSA | Name | AAC m3/yr | THLB ha | Blocks | 10-year m3 | Objective CAD |",
        "|---|---|---:|---:|---:|---:|---:|",
        *[
            f"| {row['tsa_code']} | {row['tsa_name']} | {fmt_int(row['aac_m3_per_year'])} | "
            f"{fmt_int(row['thlb_achieved_ha'])} | {row['blocks']:,} | "
            f"{fmt_m3(row['plan_total_m3'])} | {fmt_int(row['objective_cad'])} |"
            for row in screening_rows
        ],
        "",
        "## Limits",
        "",
        "- The models are 200-year base-case reproductions, not AAC determinations.",
        "- TSA 46 and 47 are Great Bear Rainforest screening models and are outside",
        "  the TSR base-case gate.",
        "- Validated stock metrics are simulated from the pinned base-case datasets",
        "  and schedules; the release records the source in `stock_source`.",
        "- Ending stock is a release metric, not a binding TSR stock-floor constraint.",
        f"- {summary['over_scheduled_instances']} instances over-schedule by more than 1.1x",
        "  because the published level targets are minimum-only. The release reports the",
        "  target-satisfying volume and the simulated harvest separately; tightening the",
        "  even-flow band is a v2 item.",
        "",
    ]
    path.write_text("\n".join(lines), encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", default="bc-scale-v1.2")
    parser.add_argument("--instances", type=Path, default=DEFAULT_INSTANCES)
    parser.add_argument("--out", type=Path, default=None)
    parser.add_argument("--skip-simulate", action="store_true")
    parser.add_argument("--jobs", type=int, default=4)
    args = parser.parse_args(argv)

    out = args.out or (PORTAL / "releases" / args.version)
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)

    audit = pd.read_csv(AUDIT)
    counts = {
        "validated": int((audit["base_case_status"] == "validated").sum()),
        "review": int((audit["base_case_status"] == "review").sum()),
        "screening_only": int((audit["base_case_status"] == "screening_only").sum()),
    }
    gate = subprocess.run(
        [sys.executable, str(PORTAL / "scripts" / "audit_instance_provenance.py"), "--check"],
        cwd=PORTAL,
        capture_output=True,
        text=True,
        check=False,
    )
    gate_text = gate.stdout + gate.stderr
    (out / "gate_report.txt").write_text(gate_text, encoding="utf-8")

    previous_stock = load_previous_stock(
        PORTAL / "releases" / "bc-scale-v1.1" / "validated_instances.csv"
    )
    rows, problems = build_instances(
        args.instances,
        simulate=not args.skip_simulate,
        jobs=args.jobs,
        previous_stock=previous_stock,
    )
    screening_rows, screening_problems = build_screening_instances(args.instances)
    problems.extend(screening_problems)
    summary = provincial_summary(rows)
    manifest = {
        "schema_version": "fresh.tsa_portal.bc_scale_release.v1",
        "release": args.version,
        "generated_utc": datetime.now(UTC).isoformat(timespec="seconds"),
        "portal_git_commit": git_commit(PORTAL),
        "instances_git_commit": git_commit(args.instances),
        "gate": {
            "passed": gate.returncode == 0,
            "exit_code": gate.returncode,
            **counts,
        },
        "counts": {
            "catalogued": len(audit),
            **counts,
        },
        "stock_source": "ws4_simulate" if not args.skip_simulate else "carried_forward_bc_scale_v1.1",
        "provincial": summary,
        "instances": rows,
        "screening_instances": screening_rows,
        "problems": problems,
    }
    (out / "release_manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    (out / "provincial_summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    write_csv(out / "validated_instances.csv", rows)
    write_screening_csv(out / "screening_instances.csv", screening_rows)
    write_summary_md(out / "provincial_summary.md", args.version, summary, rows)
    write_readme(out / "README.md", args.version, manifest, summary, screening_rows)

    checksum_targets = [
        "README.md",
        "release_manifest.json",
        "provincial_summary.json",
        "provincial_summary.md",
        "validated_instances.csv",
        "screening_instances.csv",
        "gate_report.txt",
    ]
    lines = [f"{sha256_file(out / name)}  {name}" for name in checksum_targets]
    (out / "SHA256SUMS").write_text("\n".join(lines) + "\n", encoding="utf-8")

    print(
        json.dumps(
            {
                "release": args.version,
                "gate_passed": gate.returncode == 0,
                "validated": counts["validated"],
                "review": counts["review"],
                "screening_only": counts["screening_only"],
                "screening_instances": len(screening_rows),
                "problems": problems,
                "provincial": summary,
            },
            indent=2,
        )
    )
    return 0 if gate.returncode == 0 and not problems and summary["all_feasible"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
