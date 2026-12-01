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


def build_instances(
    instances_root: Path, simulate: bool, jobs: int = 4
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
                "dataset": f"{slug}/ws4/build/compiled-reconstructed",
                "run": str(run_path),
                "base_case_target_m3": target_total,
                "base_case_scheduled_m3": scheduled_total,
                "base_case_m3_per_year": round(scheduled_total / HORIZON_YEARS, 3),
                "feasible": feasible,
                "simulated_harvest_m3": None,
                "simulated_m3_per_year": None,
                "over_schedule_ratio": None,
                **empty_stock,
                "checksums": checksums,
            }
            if not row["feasible"]:
                problems.append(f"{slug}: base case is not feasible")
            rows.append(row)
            if simulate:
                pending.append(
                    (
                        len(rows) - 1,
                        instance_root / "ws4" / "build" / "compiled-reconstructed",
                        schedule_path,
                    )
                )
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
    ]
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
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
        "- `gate_report.txt` — `make check-provenance` output.",
        "- `SHA256SUMS` — checksums for the release files.",
        "",
        "## Gate",
        "",
        f"- validated: **{manifest['counts']['validated']}**",
        f"- review: **{manifest['counts']['review']}**",
        f"- screening-only: **{manifest['counts']['screening_only']}**",
        f"- gate passed: **{manifest['gate']['passed']}**",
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
        "## Limits",
        "",
        "- The models are 200-year base-case reproductions, not AAC determinations.",
        "- TSA 46 and 47 are Great Bear Rainforest screening models and are outside",
        "  the TSR base-case gate.",
        "- Ending stock is simulated from each instance's base-case schedule; it is",
        "  a release metric, not yet a binding TSR stock-floor constraint for every TSA.",
        f"- {summary['over_scheduled_instances']} instances over-schedule by more than 1.1x",
        "  because the published level targets are minimum-only. The release reports the",
        "  target-satisfying volume and the simulated harvest separately; tightening the",
        "  even-flow band is a v2 item.",
        "",
    ]
    path.write_text("\n".join(lines), encoding="utf-8")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--version", default="bc-scale-v1.1")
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

    rows, problems = build_instances(
        args.instances, simulate=not args.skip_simulate, jobs=args.jobs
    )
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
        "provincial": summary,
        "instances": rows,
        "problems": problems,
    }
    (out / "release_manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n", encoding="utf-8"
    )
    (out / "provincial_summary.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf-8"
    )
    write_csv(out / "validated_instances.csv", rows)
    write_summary_md(out / "provincial_summary.md", args.version, summary, rows)
    write_readme(out / "README.md", args.version, manifest, summary)

    checksum_targets = [
        "README.md",
        "release_manifest.json",
        "provincial_summary.json",
        "provincial_summary.md",
        "validated_instances.csv",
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
                "problems": problems,
                "provincial": summary,
            },
            indent=2,
        )
    )
    return 0 if gate.returncode == 0 and not problems and summary["all_feasible"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
