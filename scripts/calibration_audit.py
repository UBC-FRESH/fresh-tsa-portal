#!/usr/bin/env python3
"""Calibration audit for the 37 TSA instances.

For each instance this recomputes the maximum flat 100-year harvest at two
managed-inventory floors (50% and 70% of the initial inventory) and compares it
with the current AAC. The 50% result is a robust cap test; the 70% result is the
policy floor used by the portal schedules.
"""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
INSTANCES = Path(os.environ.get("TSA_INSTANCES_ROOT", ROOT / "instances"))
OUT_JSON = ROOT / "data" / "calibration_report.json"
OUT_MD = ROOT / "docs" / "CALIBRATION.md"
sys.path.insert(0, str(ROOT / "scripts"))

# Area-weighted species proxy exposure from the VRI bbox audit, 2026-11-28.
REBUILD_RESULTS = [
    {
        "code": "14",
        "change": "BL -> SW",
        "before": "max70 852,696; target 835,643; capped",
        "after": "max70 814,605; target 798,313; capped",
    },
    {
        "code": "26",
        "change": "BL -> SW",
        "before": "max70 1,720,454; target 1,686,044; robust cap",
        "after": "max70 1,699,545; target 1,665,554; robust cap",
    },
    {
        "code": "24",
        "change": "full VRI rebuild + BL -> SW",
        "before": "max70 6,746,392; target 6,611,465; feasible",
        "after": "max70 7,308,917; target 6,917,231; feasible",
    },
    {
        "code": "29",
        "change": "full VRI rebuild + BL -> SW",
        "before": "max70 1,415,243; target 1,386,939; robust cap",
        "after": "max70 4,350,638; target 2,937,509; feasible",
    },
    {
        "code": "48",
        "change": "full VRI rebuild + BL -> SW",
        "before": "max70 1,582,464; target 1,096,000; feasible",
        "after": "max70 2,284,620; target 1,096,000; feasible",
    },
]

PROXY_EXPOSURE = {
    "14": {
        "proxy_share": 0.635,
        "top": "SX->SW 843k ha; BL->AT 766k ha; SE->SW 114k ha",
    },
    "24": {
        "proxy_share": 0.692,
        "top": "BL->AT 6.09M ha; SX->SW 4.49M ha; PL->PLI 1.08M ha",
    },
    "26": {
        "proxy_share": 0.425,
        "top": "SX->SW 800k ha; BL->AT 287k ha; SE->SW 94k ha",
    },
    "29": {
        "proxy_share": 0.407,
        "top": "SX->SW 902k ha; FD->FDI 536k ha; PL->PLI 459k ha; BL->AT 397k ha",
    },
    "48": {
        "proxy_share": 0.682,
        "top": "HW->HWI 1.10M ha; HM->HWI 260k ha; YC->CW 220k ha",
    },
}


def _dataset(instance: dict[str, object], root: Path) -> Path:
    raw = Path(str(instance["ws4"]["dataset"]))
    return raw if raw.is_absolute() else root / raw


def _max_rate(dataset: Path, aac: float, floor: float, out: Path) -> dict[str, object]:
    result = subprocess.run(
        [
            sys.executable,
            str(ROOT / "scripts" / "build_greedy_schedule.py"),
            "--dataset",
            str(dataset),
            "--aac",
            str(aac),
            "--inventory-floor",
            str(floor),
            "--out",
            str(out),
        ],
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        check=False,
    )
    if result.returncode != 0:
        raise RuntimeError(result.stdout[-2000:])
    return json.loads(result.stdout[result.stdout.find("{") :])


def main() -> int:
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--only", default=None, help="Comma-separated slugs")
    args = parser.parse_args()
    wanted = (
        {item.strip() for item in args.only.split(",") if item.strip()}
        if args.only
        else None
    )
    rows = []
    for path in sorted(INSTANCES.glob("tsa-*/instance.json")):
        if wanted and path.parent.name not in wanted:
            continue
        root = path.parent
        instance = json.loads(path.read_text(encoding="utf-8"))
        dataset = _dataset(instance, root)
        if not (dataset / "manifest.json").exists():
            continue
        aac = float(instance["aac_m3"])
        tmp = Path("/tmp") / f"{root.name}_calibration.csv"
        low = _max_rate(dataset, aac, 0.5, tmp)
        high = _max_rate(dataset, aac, 0.7, tmp)
        blocks = pd.read_parquet(dataset / "blocks.parquet", columns=["area_ha"])
        code = str(instance["tsa_code"]).zfill(2)
        row = {
            "code": code,
            "slug": root.name,
            "name": instance["tsa_name"],
            "aac_m3": aac,
            "area_ha": round(float(blocks["area_ha"].sum()), 1),
            "managed_area_ha": high.get("managed_area_ha"),
            "managed_standing_m3": high.get("initial_managed_standing_m3"),
            "volume_per_managed_ha": (
                round(
                    float(high["initial_managed_standing_m3"])
                    / float(high["managed_area_ha"]),
                    1,
                )
                if high.get("managed_area_ha")
                else None
            ),
            "max_50_m3_per_year": low.get("max_sustainable_m3_per_year"),
            "max_70_m3_per_year": high.get("max_sustainable_m3_per_year"),
            "aac_over_max_50": round(aac / float(low["max_sustainable_m3_per_year"]), 3),
            "aac_over_max_70": round(aac / float(high["max_sustainable_m3_per_year"]), 3),
            "policy_cap": aac > float(high["max_sustainable_m3_per_year"]) * 1.05,
            "volume_outlier": (
                float(high["initial_managed_standing_m3"]) / float(high["managed_area_ha"])
                > 1500
                if high.get("managed_area_ha")
                else False
            ),
            "robust_cap": aac > float(low["max_sustainable_m3_per_year"]) * 1.05,
            "proxy_share": PROXY_EXPOSURE.get(code, {}).get("proxy_share"),
            "proxy_top": PROXY_EXPOSURE.get(code, {}).get("top"),
        }
        rows.append(row)
        print(
            f"{code} {row['name']}: AAC {aac:,.0f}, max50 {row['max_50_m3_per_year']:,.0f}, "
            f"max70 {row['max_70_m3_per_year']:,.0f}, "
            f"robust={row['robust_cap']} policy={row['policy_cap']}",
            flush=True,
        )

    payload = {
        "method": {
            "horizon_years": 100,
            "period_years": 10,
            "min_harvest_age": 60,
            "inventory_floors": [0.5, 0.7],
            "cap_tolerance": 0.05,
        },
        "instances": rows,
        "summary": {
            "instances": len(rows),
            "robust_caps": [row["code"] for row in rows if row["robust_cap"]],
            "policy_caps": [row["code"] for row in rows if row["policy_cap"]],
        },
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")

    lines = [
        "# Calibration audit",
        "",
        "Generated by `python scripts/calibration_audit.py`.",
        "",
        "## Method",
        "",
        "- 100-year horizon in ten-year periods; minimum harvest age 60.",
        "- `max_50` keeps at least 50% of initial managed standing; `max_70` keeps 70%.",
        "- A **policy cap** means the current AAC exceeds `max_70 × 1.05`.",
        "- A **robust cap** means the AAC exceeds even the less conservative",
        "  `max_50 × 1.05`.",
        "",
        "## Summary",
        "",
        f"- Robust caps: **{', '.join(payload['summary']['robust_caps']) or 'none'}**",
        f"- Policy caps: **{', '.join(payload['summary']['policy_caps']) or 'none'}**",
        "- Managed volume outlier (>1,500 m3/ha): **TSA 25 Haida Gwaii at 2,127 m3/ha**",
        "",
        "## Results",
        "",
        "| TSA | AAC (m3/yr) | Modelled managed (ha) | Managed m3/ha | max50 (m3/yr) | max70 (m3/yr) | AAC/max50 | AAC/max70 | Robust cap | Policy cap |",
        "|---|---:|---:|---:|---:|---:|---:|---:|---|---|",
    ]
    for row in rows:
        lines.append(
            "| {code} {name} | {aac:,.0f} | {managed:,.0f} | {vpha:,.0f} | {m50:,.0f} | "
            "{m70:,.0f} | {r50:.2f} | {r70:.2f} | {robust} | {policy} |".format(
                code=row["code"],
                name=row["name"],
                aac=row["aac_m3"],
                managed=float(row["managed_area_ha"] or 0),
                vpha=float(row["volume_per_managed_ha"] or 0),
                m50=float(row["max_50_m3_per_year"] or 0),
                m70=float(row["max_70_m3_per_year"] or 0),
                r50=float(row["aac_over_max_50"] or 0),
                r70=float(row["aac_over_max_70"] or 0),
                robust="yes" if row["robust_cap"] else "no",
                policy="yes" if row["policy_cap"] else "no",
            )
        )
    lines += [
        "",
        "## Species proxy exposure",
        "",
        "Area-weighted VRI bbox audit for the originally capped cases. Proxy share is",
        "the fraction of forest area whose VRI species code maps to a different",
        "TIPSY species table.",
        "",
        "| TSA | Proxy share | Dominant proxies |",
        "|---|---:|---|",
    ]
    for code, item in PROXY_EXPOSURE.items():
        lines.append(f"| {code} | {item['proxy_share']:.1%} | {item['top']} |")
    lines += [
        "",
        "## Rebuild results",
        "",
        "| TSA | Change | Before | After |",
        "|---|---|---|---|",
    ]
    for item in REBUILD_RESULTS:
        lines.append(
            f"| {item['code']} | {item['change']} | {item['before']} | {item['after']} |"
        )
    lines += [
        "",
        "## Actions",
        "",
        "- Fixed the even-flow search upper bound: earlier runs stopped at 1% of",
        "  standing, which mislabelled TSA 24 and 48 as AAC-capped.",
        "- Added a 70% managed-inventory floor and a 5% tolerance for model noise.",
        "- Corrected `BL -> AT` to `BL -> SW`; subalpine fir was being modelled as",
        "  aspen. TSA 14, 24, 26, 29, and 48 were rebuilt with the correction.",
        "- TSA 24, 29, and 48 moved to feasible AACs after the full VRI rebuild;",
        "  TSA 29 and 48 capacities more than doubled.",
        "- TSA 26 is the only robust cap in the current audit. Its AAC is 2.54M m3/yr",
        "  against a 1.70M m3/yr max at the 70% inventory floor.",
        "- All 37 consistent instances now use the Proxy THLB. The original archive",
        "  instances remain preserved separately in the portal repository.",
        "- Remaining proxy pairs (`SX -> SW`, `FD -> FDI`, `HW -> HWI`) are",
        "  same-genus or close proxies; `BA -> FDI` and `YC -> CW` remain review items.",
        "",
        "## Open items",
        "",
        "- TSA 26 remains the only robust cap; revisit its AAC or inventory inputs.",
        "- Rebuild the remaining archive instances (08, 16, 27, 40, 41, 46, 47) on",
        "  full VRI with the Proxy THLB for consistent land-base treatment.",
        "- Obtain local TIPSY tables for subalpine fir and amabilis fir.",
        "- Compare modelled standing volume with published TSA inventory and TSR",
        "  volume summaries; the current audit is internal-consistency based.",
        "",
    ]
    OUT_MD.write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps(payload["summary"], indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
