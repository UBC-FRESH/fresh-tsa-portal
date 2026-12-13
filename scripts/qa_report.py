#!/usr/bin/env python3
"""Build a QA and calibration report for every portal instance.

The report follows the *current* portal contract:

* validated instances use their 200-year base-case run summary and the
  compiled dataset recorded in ``instance.json``;
* the two GBR screening instances use ``compiled-spatial`` and their 10-year
  spatial THLB plan;
* the catalog AAC table is authoritative for the harvest/AAC ratio, and an
  instance/catalog mismatch is reported as a flag;
* ``even-flow`` base cases are reported as such instead of being flagged as
  "not optimized".

It writes ``data/qa_report.json`` for the portal API and ``docs/QA.md`` for
reviewers.
"""

from __future__ import annotations

import json
import os
import subprocess
from pathlib import Path

import pandas as pd
import yaml

ROOT = Path(__file__).resolve().parents[1]
_CONSISTENT = ROOT.parent / "tsa-instances-consistent"
_DEFAULT_INSTANCES = _CONSISTENT if _CONSISTENT.is_dir() else ROOT / "instances"
INSTANCES = Path(os.environ.get("TSA_INSTANCES_ROOT", _DEFAULT_INSTANCES))
OUT_JSON = ROOT / "data" / "qa_report.json"
OUT_MD = ROOT / "docs" / "QA.md"
CATALOG_AAC = ROOT / "config" / "tsa_aac.csv"


def _catalog_aac() -> dict[str, float]:
    frame = pd.read_csv(CATALOG_AAC, dtype={"tsa_code": str})
    return {
        str(row.tsa_code).strip().split(".")[0].zfill(2): float(row.aac_m3)
        for row in frame.itertuples(index=False)
    }


def _read_json(path: Path) -> dict:
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return {}


def _dataset(instance: dict, root: Path, plan: dict | None) -> Path | None:
    raw = ""
    if plan:
        raw = str(plan.get("compiled_dataset") or "")
    if not raw:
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


STOCK = "feature.Yield.managed.Total"


def _ending_inventory(root: Path) -> dict[str, object]:
    """Report how the instance expresses its ending-inventory constraint.

    The project formulation is a non-declining-yield (NDY) flow target on
    managed growing stock over the final periods, which mitigates the
    deterministic end-of-horizon drawdown. A legacy final-stock floor is
    reported as such; it is not a gate.
    """
    for name in ("base_case_ndy_stock.yaml", "base_case.yaml", "base_case_stock_guard.yaml"):
        path = root / "ws4" / "targets" / name
        if not path.is_file():
            continue
        try:
            payload = yaml.safe_load(path.read_text(encoding="utf-8")) or {}
        except (OSError, yaml.YAMLError):
            continue
        for target in payload.get("targets", []):
            if str(target.get("account")) != STOCK:
                continue
            flow = str(target.get("flow") or "").lower()
            if flow == "ndy":
                return {
                    "formulation": "stock_ndy",
                    "file": name,
                    "flow_start_period": target.get("flow_start_period"),
                    "flow_end_period": target.get("flow_end_period"),
                }
            if flow in ("", "none") and target.get("period"):
                return {
                    "formulation": "final_stock_floor",
                    "file": name,
                    "period": target.get("period"),
                    "minimum": target.get("minimum"),
                }
    return {"formulation": "none"}


def _schedule_summary(root: Path) -> dict:
    return _read_json(root / "ws4" / "schedule_summary.json")


def _run_summary(instance: dict, root: Path) -> dict:
    ws4 = instance.get("ws4", {})
    candidates = []
    run = str(ws4.get("run") or "")
    if run:
        candidates.append(root / run / "summary.json")
    summary = str(ws4.get("summary") or "")
    if summary:
        candidates.append(root / summary)
    for path in candidates:
        if path.is_file():
            return _read_json(path)
    return {}


def _base_case_metrics(instance: dict, root: Path) -> dict[str, object]:
    ws4 = instance.get("ws4", {})
    summary = _run_summary(instance, root)
    schedule_summary = _schedule_summary(root)
    result: dict[str, object] = {}

    scheduled = summary.get("scheduled_total_m3")
    if scheduled is None:
        scheduled = ws4.get("scheduled_volume_m3")
    periods = summary.get("periods")
    period_years = summary.get("period_years")
    achieved = summary.get("achieved_m3_per_year")
    target = summary.get("target_m3_per_year")
    if not achieved:
        achieved = schedule_summary.get("achieved_m3_per_year")
    if not target:
        target = schedule_summary.get("target_m3_per_year")
    achieved_values = achieved if isinstance(achieved, (list, tuple)) else None
    target_values = target if isinstance(target, (list, tuple)) else None

    profile = root / "ws4" / "targets" / "base_case_profile.csv"
    if profile.is_file():
        # The release profile is annual; its row count is the run horizon.
        horizon = float(len(pd.read_csv(profile)))
    elif periods and period_years:
        horizon = float(periods) * float(period_years)
    elif achieved_values:
        periods = len(achieved_values)
        annual_sum = float(sum(achieved_values))
        if scheduled and annual_sum:
            period_years = float(scheduled) / annual_sum
        horizon = float(periods) * float(period_years or 0)
    else:
        horizon = 0.0
    result["horizon_years"] = round(float(horizon), 3)
    result["periods"] = periods
    result["period_years"] = period_years
    result["harvest_m3"] = round(float(scheduled), 2) if scheduled else 0.0
    result["feasible"] = summary.get("feasible", schedule_summary.get("feasible"))
    if achieved_values:
        series = pd.Series([float(value) for value in achieved_values])
        mean = float(series.mean()) if len(series) else 0.0
        result["even_flow_cv"] = (
            round(float(series.std(ddof=0) / mean), 4) if mean else None
        )
        result["harvest_min_m3"] = round(float(series.min()), 2)
        result["harvest_max_m3"] = round(float(series.max()), 2)
    if target_values:
        result["target_m3_per_year"] = [round(float(value), 2) for value in target_values]
    elif target is not None:
        result["target_m3_per_year"] = round(float(target), 2)
    return result


def _screening_metrics(plan: dict, root: Path) -> dict[str, object]:
    summary_path = root / str(plan.get("plan_summary") or "")
    summary = _read_json(summary_path) if summary_path.is_file() else {}
    total = float(
        (summary.get("production_total") or {}).get("sawlog")
        or plan.get("production_total_m3")
        or 0
    )
    aac = float(plan.get("aac_m3_per_year") or 0)
    horizon = 10.0
    return {
        "horizon_years": horizon,
        "harvest_m3": round(total, 2),
        "feasible": summary.get("termination_condition") == "optimal",
        "termination": summary.get("termination_condition"),
        "objective_cad": summary.get("objective_cad"),
        "even_flow_cv": 0.0,
        "harvest_min_m3": round(total / horizon, 2),
        "harvest_max_m3": round(total / horizon, 2),
        "aac_m3": aac,
        "thlb_target_ha": plan.get("thlb_target_ha"),
        "thlb_achieved_ha": plan.get("thlb_achieved_ha"),
        "geometry_coverage_pct": plan.get("geometry_coverage_pct"),
    }


def _row(slug: str, catalog_aac: dict[str, float]) -> dict[str, object]:
    root = INSTANCES / slug
    instance = _read_json(root / "instance.json")
    plan = instance.get("screening_tactical_plan")
    tier = "screening" if plan else "validated"
    code = str(instance.get("tsa_code") or "").zfill(2)
    flags: list[str] = []
    row: dict[str, object] = {
        "slug": slug,
        "code": code,
        "name": instance.get("tsa_name"),
        "tier": tier,
        "status": instance.get("model_status"),
        "instance_aac_m3": instance.get("aac_m3"),
        "catalog_aac_m3": catalog_aac.get(code),
        "schedule_kind": "screening_plan" if plan else "even_flow",
        "dataset": None,
    }
    dataset = _dataset(instance, root, plan)
    row["dataset"] = str(dataset) if dataset else None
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
        row.update(_dataset_metrics(dataset))
    except Exception as error:  # noqa: BLE001 - report every broken instance
        flags.append(f"dataset read failed: {error}")

    schedule_summary = _schedule_summary(root)
    standing = schedule_summary.get("initial_managed_standing_m3")
    if standing is None:
        standing = instance.get("ws4", {}).get("standing_volume_m3")
    row["standing_m3"] = round(float(standing), 2) if standing else 0.0
    managed_area = float(row.get("managed_area_ha") or 0)
    if row["standing_m3"] and managed_area:
        managed_vpha = float(row["standing_m3"]) / managed_area
        row["managed_volume_per_ha"] = round(managed_vpha, 1)
        if managed_vpha > 1500:
            flags.append("managed volume > 1500 m3/ha")
        if managed_vpha < 100:
            flags.append("managed volume < 100 m3/ha")
    area = float(row.get("area_ha") or 0)
    if row["standing_m3"] and area:
        row["volume_per_ha"] = round(float(row["standing_m3"]) / area, 1)

    if plan:
        row.update(_screening_metrics(plan, root))
        aac = float(row.get("catalog_aac_m3") or row.get("aac_m3") or 0)
        if abs(float(plan.get("thlb_target_ha") or 0) - float(plan.get("thlb_achieved_ha") or 0)) > 0.01:
            flags.append("spatial THLB target/achieved mismatch")
        if float(plan.get("geometry_coverage_pct") or 0) < 99.9:
            flags.append("spatial geometry coverage below 100%")
        if row.get("termination") != "optimal":
            flags.append("spatial screening plan is not optimal")
        row["schedule_kind"] = "screening_plan"
    else:
        row.update(_base_case_metrics(instance, root))
        aac = float(row.get("catalog_aac_m3") or instance.get("aac_m3") or 0)
        if instance.get("ws4", {}).get("optimized"):
            row["schedule_kind"] = "optimized"
        if row.get("feasible") is False:
            flags.append("base-case run is not feasible")

    horizon = float(row.get("horizon_years") or 0)
    harvest = float(row.get("harvest_m3") or 0)
    if aac and horizon and harvest:
        ratio = harvest / (aac * horizon)
        row["harvest_aac_ratio"] = round(ratio, 3)
        if ratio < 0.5:
            flags.append("harvest < 50% of horizon AAC")
        if ratio > 1.5:
            flags.append("harvest > 150% of horizon AAC")
    instance_aac = instance.get("aac_m3")
    if instance_aac and row.get("catalog_aac_m3"):
        if abs(float(instance_aac) - float(row["catalog_aac_m3"])) > 1:
            flags.append("instance/catalog AAC mismatch")

    fraction = row.get("managed_fraction")
    if fraction in (0, None):
        flags.append("no managed THLB area")
    elif float(fraction) > 0.95:
        flags.append("managed fraction > 95% (THLB may be missing)")
    row["ending_inventory"] = _ending_inventory(root)
    row["ending_inventory_label"] = _ending_label(row["ending_inventory"])
    # The published stock-NDY scenario result, when the instance carries one.
    row["ndy_stock"] = (instance.get("ws4") or {}).get("ndy_stock")
    change = None
    initial = schedule_summary.get("initial_managed_standing_m3")
    final = schedule_summary.get("final_managed_standing_m3")
    if initial and final:
        change = (float(final) - float(initial)) / float(initial)
        row["standing_change_pct"] = round(change, 4)
        if change < -0.75:
            flags.append("final standing inventory < 25% of initial")
    cv = row.get("even_flow_cv")
    if cv is not None and float(cv) > 0.25:
        flags.append("harvest variability > 25%")
    row["flags"] = flags
    return row


def _ending_label(payload: dict) -> str:
    kind = payload.get("formulation")
    if kind == "stock_ndy":
        return f"stock NDY p{payload.get('flow_start_period')}–{payload.get('flow_end_period')}"
    if kind == "final_stock_floor":
        return "legacy final-stock floor"
    return "none"


def _ndy_cell(scenario: dict | None) -> str:
    """Render the stock-NDY scenario result for the QA table."""
    if not scenario:
        return "—"
    window = scenario.get("ndy_window_periods") or []
    span = f"p{window[0]}–{window[1]}" if len(window) == 2 else "?"
    ratio = scenario.get("final_over_initial")
    return (
        f"{span} · {scenario.get('ndy_met')}/{scenario.get('ndy_rows')} met · "
        f"final/initial {ratio if ratio is not None else '—'}"
    )


def main() -> int:
    catalog_aac = _catalog_aac()
    rows = [
        _row(path.parent.name, catalog_aac)
        for path in sorted(INSTANCES.glob("tsa-*/instance.json"))
    ]
    payload = {
        "generated_from": str(INSTANCES),
        "instances": rows,
        "summary": {
            "instances": len(rows),
            "valid": sum(1 for row in rows if row.get("valid")),
            "validated": sum(1 for row in rows if row.get("tier") == "validated"),
            "screening": sum(1 for row in rows if row.get("tier") == "screening"),
            "optimized": sum(1 for row in rows if row.get("schedule_kind") == "optimized"),
            "even_flow": sum(1 for row in rows if row.get("schedule_kind") == "even_flow"),
            "flagged": sum(1 for row in rows if row.get("flags")),
            "aac_mismatch": sum(
                1 for row in rows if "instance/catalog AAC mismatch" in (row.get("flags") or [])
            ),
            "ndy_scenarios": sum(1 for row in rows if row.get("ndy_stock")),
            "ndy_satisfied": sum(
                1 for row in rows if (row.get("ndy_stock") or {}).get("ndy_satisfied")
            ),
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
        f"- Validated instances: **{payload['summary']['validated']}**",
        f"- Screening instances: **{payload['summary']['screening']}**",
        f"- Optimized schedules: **{payload['summary']['optimized']}**",
        f"- Even-flow base cases: **{payload['summary']['even_flow']}**",
        f"- Instances with flags: **{payload['summary']['flagged']}**",
        f"- Instance/catalog AAC mismatches: **{payload['summary']['aac_mismatch']}**",
        f"- Stock-NDY scenarios published: **{payload['summary']['ndy_scenarios']}** "
        f"({payload['summary']['ndy_satisfied']} with the closing window satisfied)",
        "",
        "## Instance metrics",
        "",
        "| TSA | Tier | Blocks | Area (ha) | Managed (ha) | Standing (m3) | Managed m3/ha | Horizon (yr) | Harvest (m3) | Harvest/AAC | CV | Ending inventory | Stock NDY run | Flags |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---|",
    ]
    for row in rows:
        lines.append(
            "| {code} {name} | {tier} | {blocks:,} | {area:,.0f} | {managed:,.0f} | "
            "{standing:,.0f} | {vpha:.0f} | {horizon:,.0f} | {harvest:,.0f} | "
            "{ratio:.2f} | {cv} | {ending} | {ndy} | {flags} |".format(
                code=row.get("code"),
                name=row.get("name"),
                tier=row.get("tier"),
                blocks=int(row.get("blocks") or 0),
                area=float(row.get("area_ha") or 0),
                managed=float(row.get("managed_area_ha") or 0),
                standing=float(row.get("standing_m3") or 0),
                vpha=float(row.get("managed_volume_per_ha") or 0),
                horizon=float(row.get("horizon_years") or 0),
                harvest=float(row.get("harvest_m3") or 0),
                ratio=float(row.get("harvest_aac_ratio") or 0),
                cv=("—" if row.get("even_flow_cv") is None else f"{float(row['even_flow_cv']):.3f}"),
                ending=_ending_label(row.get("ending_inventory") or {}),
                ndy=_ndy_cell(row.get("ndy_stock")),
                flags="; ".join(row.get("flags") or []) or "—",
            )
        )
    lines += [
        "",
        "## Method notes",
        "",
        "- The consistent instance bundle is used by default; `TSA_INSTANCES_ROOT` overrides it.",
        "- Validated instances use the 200-year base-case run summary and the compiled dataset in `instance.json`.",
        "- TSA 46/47 use `compiled-spatial`, the spatial THLB reconstruction and the 10-year spatial plan.",
        "- `Harvest/AAC` compares executed harvest with catalog AAC × the actual run horizon.",
        "- `Managed m3/ha` uses initial managed standing volume and managed area, not gross TSA area.",
        "- Even-flow base cases are reported as such; they are not flagged for not being optimized.",
        "- Instance/catalog AAC mismatches are reported, not silently corrected.",
        "- Ending inventory is reported as a formulation, not scored: the project form is a stock NDY flow target over the final periods; the legacy 90% final-stock floor is labelled as such.",
        "- The 50%/70% inventory-floor capacity probe in `docs/CALIBRATION.md` is a diagnostic, not a gate.",
        "- The spatial THLB is a calibrated public FEMIC/VRI pattern, not an official TSR THLB.",
        "- GBR managed volume per hectare above 1,500 m3/ha is a coastal old-growth flag, not a curve correction.",
        "",
    ]
    OUT_MD.write_text("\n".join(lines), encoding="utf-8")
    print(f"wrote {OUT_JSON} and {OUT_MD}")
    print(json.dumps(payload["summary"], indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
