#!/usr/bin/env python3
"""Build a TSA-level metadata index from downloaded FEMIC TSR documents.

The index normalises the key land-base and harvest-flow facts from the latest
AAC rationale and data package, and compares them with a portal instance. It is
intended for cross-checking, not for replacing the official TSR.
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import tempfile
from datetime import UTC, datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
DEFAULT_CORPUS = Path("/srv/shared-data/gep/ws4/tsr-quesnel/corpus")
DEFAULT_DOCUMENTS = Path("/srv/shared-data/gep/ws4/tsr-quesnel/metadata/tsa_documents.json")
DEFAULT_CANDIDATES = Path(
    "/srv/shared-data/gep/ws4/tsr-quesnel/metadata/tsa_candidate_facts.json"
)
DEFAULT_SCAN = Path("/srv/shared-data/gep/ws4/tsr-quesnel/text")

NUM = r"[\d][\d\s\u00a0,]*"


def _number(value: str) -> int:
    return int(re.sub(r"[^\d]", "", value))


def _pdf_text(pdf: Path, cache: Path) -> str:
    cache.parent.mkdir(parents=True, exist_ok=True)
    if not cache.exists() or cache.stat().st_mtime < pdf.stat().st_mtime:
        subprocess.run(
            ["pdftotext", "-layout", str(pdf), str(cache)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
    return cache.read_text(encoding="utf-8", errors="ignore")


def _page(text: str, start: int) -> int:
    return text[:start].count("\f") + 1


def _search(text: str, pattern: str) -> dict[str, object] | None:
    match = re.search(pattern, text, flags=re.IGNORECASE | re.DOTALL)
    if not match:
        return None
    return {
        "value": match.group(1),
        "snippet": " ".join(match.group(0).split())[:500],
        "page": _page(text, match.start()),
    }


def _find_documents(
    documents_path: Path, tsa_code: str, corpus: Path
) -> list[dict[str, object]]:
    payload = json.loads(documents_path.read_text(encoding="utf-8"))
    rows = payload.get("documents", payload) if isinstance(payload, dict) else payload
    selected = []
    for row in rows:
        if str(row.get("tsa_code", "")).zfill(2) != tsa_code.zfill(2):
            continue
        selected.append(row)
    return selected


def _document_path(row: dict[str, object], corpus: Path) -> Path | None:
    raw = row.get("cache_path") or row.get("local_path") or row.get("relative_path")
    if raw:
        candidate = Path(str(raw))
        if candidate.exists():
            return candidate
        candidate = corpus / "tsa" / f"tsa_{str(row.get('tsa_code', '')).zfill(2)}" / str(raw)
        if candidate.exists():
            return candidate
        candidate = corpus / str(raw)
        if candidate.exists():
            return candidate
    url = str(row.get("url") or row.get("source_url") or "")
    name = Path(url).name
    matches = list(corpus.rglob(name)) if name else []
    return matches[0] if matches else None


def _pick(rows: list[dict[str, object]], document_type: str) -> dict[str, object] | None:
    matches = [row for row in rows if row.get("document_type") == document_type]
    if not matches:
        return None
    return max(matches, key=lambda row: int(row.get("cycle_year") or 0))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--tsa", required=True)
    parser.add_argument("--corpus", type=Path, default=DEFAULT_CORPUS)
    parser.add_argument("--documents", type=Path, default=DEFAULT_DOCUMENTS)
    parser.add_argument("--candidates", type=Path, default=DEFAULT_CANDIDATES)
    parser.add_argument("--instance-root", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--markdown", type=Path, default=None)
    parser.add_argument("--diagnosis", type=Path, default=None)
    args = parser.parse_args(argv)

    code = args.tsa.zfill(2)
    rows = _find_documents(args.documents, code, args.corpus)
    rationale_row = _pick(rows, "rationale")
    dp_row = _pick(rows, "data_package")
    if rationale_row is None:
        raise SystemExit("no AAC rationale document found")

    rationale_pdf = _document_path(rationale_row, args.corpus)
    if rationale_pdf is None:
        raise SystemExit("rationale PDF not found in corpus")
    with tempfile.TemporaryDirectory() as tmp:
        rationale_text = _pdf_text(rationale_pdf, Path(tmp) / "rationale.txt")
        if dp_row is not None:
            dp_pdf = _document_path(dp_row, args.corpus)
            if dp_pdf is not None:
                _pdf_text(dp_pdf, Path(tmp) / "dp.txt")

    facts: dict[str, object] = {
        "total_tsa_ha": _search(
            rationale_text,
            rf"total area of the .*? TSA is ({NUM})\s*hectares",
        ),
        "cfmlb_ha": _search(
            rationale_text,
            rf"({NUM})\s*hectares or\s+\d+\s+percent is classified as CFMLB",
        ),
        "thlb_ha": _search(
            rationale_text,
            rf"THLB assumed in\s+the base case is\s+({NUM})\s*hectares",
        ),
        "aac_m3": _search(
            rationale_text,
            rf"new AAC for the .*? TSA is ({NUM})\s*cubic metres",
        ),
        "initial_harvest_m3_per_year": _search(
            rationale_text,
            rf"initial harvest level was set at ({NUM})\s*cubic metres\s+per\s+year",
        ),
        "mid_term_harvest_m3_per_year": _search(
            rationale_text,
            rf"mid-term level of ({NUM})\s*cubic metres\s+per\s+year",
        ),
        "long_term_harvest_m3_per_year": _search(
            rationale_text,
            rf"long-term level of ({NUM})\s*cubic metres\s+per\s+year",
        ),
    }
    normalised: dict[str, object] = {}
    for key, item in facts.items():
        if item is None:
            continue
        normalised[key] = {
            "ha" if key.endswith("_ha") else "value": _number(str(item["value"])),
            "page": item["page"],
            "snippet": item["snippet"],
        }

    # Base-case periods described in the rationale.
    initial = (
        normalised.get("initial_harvest_m3_per_year", {}).get("value")
        or normalised.get("mid_term_harvest_m3_per_year", {}).get("value")
        or 1
    )
    periods = []
    if "initial_harvest_m3_per_year" in normalised:
        periods.append(
            {
                "start_year": 0,
                "end_year": 5,
                "harvest_m3_per_year": normalised["initial_harvest_m3_per_year"]["value"],
                "share_of_initial": 1.0,
                "source_page": normalised["initial_harvest_m3_per_year"]["page"],
                "label": "initial salvage phase",
            }
        )
    if "mid_term_harvest_m3_per_year" in normalised:
        rate = normalised["mid_term_harvest_m3_per_year"]["value"]
        periods.append(
            {
                "start_year": 5,
                "end_year": 70,
                "harvest_m3_per_year": rate,
                "share_of_initial": round(rate / initial, 4),
                "source_page": normalised["mid_term_harvest_m3_per_year"]["page"],
                "label": "mid-term",
            }
        )
    if "long_term_harvest_m3_per_year" in normalised:
        rate = normalised["long_term_harvest_m3_per_year"]["value"]
        periods.append(
            {
                "start_year": 70,
                "end_year": None,
                "harvest_m3_per_year": rate,
                "share_of_initial": round(rate / initial, 4),
                "source_page": normalised["long_term_harvest_m3_per_year"]["page"],
                "label": "long-term",
            }
        )

    instance_path = args.instance_root / f"tsa-{code}" / "instance.json"
    instance = json.loads(instance_path.read_text(encoding="utf-8"))
    instance_thlb = instance.get("grid", {}).get("managed_area_ha")
    proxy_summary_path = args.instance_root / f"tsa-{code}" / "provenance" / "thlb.summary.json"
    proxy_thlb = None
    if proxy_summary_path.exists():
        proxy_thlb = json.loads(proxy_summary_path.read_text(encoding="utf-8")).get(
            "window_area_ha"
        )
    official_thlb = normalised.get("thlb_ha", {}).get("ha")
    official_cfmlb = normalised.get("cfmlb_ha", {}).get("ha")
    official_total = normalised.get("total_tsa_ha", {}).get("ha")
    if official_thlb and official_cfmlb:
        normalised["thlb_share_of_cfmlb"] = round(official_thlb / official_cfmlb, 4)
    if official_thlb and official_total:
        normalised["thlb_share_of_tsa"] = round(official_thlb / official_total, 4)
    comparison = {
        "instance_modelled_area_ha": instance_thlb,
        "official_thlb_ha": official_thlb,
        "proxy_thlb_ha": proxy_thlb,
        "modelled_over_official_thlb": round(float(instance_thlb) / official_thlb, 4)
        if instance_thlb and official_thlb
        else None,
        "proxy_over_official_thlb": round(float(proxy_thlb) / official_thlb, 4)
        if proxy_thlb and official_thlb
        else None,
        "modelled_over_proxy_thlb": round(float(instance_thlb) / proxy_thlb, 4)
        if instance_thlb and proxy_thlb
        else None,
        "instance_aac_m3": instance.get("aac_m3"),
        "instance_max_sustainable_m3_per_year": instance.get("ws4", {}).get(
            "max_sustainable_m3_per_year"
        ),
        "instance_harvest_target_m3_per_year": instance.get("ws4", {}).get(
            "harvest_target_m3_per_year"
        ),
        "instance_target_capped": instance.get("ws4", {}).get("target_capped"),
        "current_aac_m3": instance.get("aac_m3"),
        "current_aac_effective_date": instance.get("effective_date"),
        "instance_thlb_shortfall_ha": (
            round(official_thlb - float(instance_thlb), 1)
            if official_thlb and instance_thlb
            else None
        ),
    }
    flags = []
    if comparison["modelled_over_official_thlb"] is not None and comparison[
        "modelled_over_official_thlb"
    ] < 0.8:
        flags.append("modelled fragment area is below 80% of the official TSR THLB")
    if comparison["proxy_over_official_thlb"] is not None and comparison[
        "proxy_over_official_thlb"
    ] < 0.8:
        flags.append("proxy THLB is below 80% of the official TSR THLB")
    if comparison["instance_target_capped"]:
        flags.append("instance harvest target is capped")

    diagnosis = (
        json.loads(args.diagnosis.read_text(encoding="utf-8"))
        if args.diagnosis is not None and args.diagnosis.exists()
        else None
    )
    index = {
        "tsa_code": code,
        "generated_utc": datetime.now(UTC).isoformat(timespec="seconds"),
        "documents": {
            "rationale": str(rationale_pdf),
            "rationale_url": rationale_row.get("url"),
            "rationale_cycle": rationale_row.get("cycle_label"),
            "data_package": str(_document_path(dp_row, args.corpus)) if dp_row else None,
            "data_package_url": dp_row.get("url") if dp_row else None,
            "data_package_cycle": dp_row.get("cycle_label") if dp_row else None,
        },
        "land_base": normalised,
        "aac": normalised.get("aac_m3"),
        "base_case_harvest": {
            "periods": periods,
            "note": "Quesnel base case is a three-step forecast, not even flow.",
            "source": str(rationale_pdf),
        },
        "instance": comparison,
        "diagnosis": diagnosis,
        "flags": flags,
    }
    args.out.parent.mkdir(parents=True, exist_ok=True)
    args.out.write_text(json.dumps(index, indent=2) + "\n", encoding="utf-8")
    if args.markdown:
        lb = index["land_base"]
        lines = [
            f"# TSA {code} TSR metadata index",
            "",
            "Official TSR facts and portal-instance cross-check.",
            "",
            "## Land base",
            "",
            f"- Total TSA area: **{lb.get('total_tsa_ha', {}).get('ha', 0):,} ha** (page {lb.get('total_tsa_ha', {}).get('page')})",
            f"- CFMLB: **{lb.get('cfmlb_ha', {}).get('ha', 0):,} ha** (page {lb.get('cfmlb_ha', {}).get('page')})",
            f"- THLB: **{lb.get('thlb_ha', {}).get('ha', 0):,} ha** ({lb.get('thlb_share_of_cfmlb', 0):.1%} of CFMLB; page {lb.get('thlb_ha', {}).get('page')})",
            f"- 2017 AAC: **{index['aac']['value']:,} m3/yr** (page {index['aac']['page']})",
            f"- Current AAC: **{comparison['current_aac_m3']:,} m3/yr** effective {comparison['current_aac_effective_date']}",
            "",
            "## Base-case harvest flow",
            "",
            "| Period | Years | Harvest (m3/yr) | Share of initial | Source page |",
            "|---|---:|---:|---:|---:|",
        ]
        for period in index["base_case_harvest"]["periods"]:
            end = period["end_year"] if period["end_year"] is not None else "long term"
            lines.append(
                f"| {period['label']} | {period['start_year']}-{end} | "
                f"{period['harvest_m3_per_year']:,} | {period['share_of_initial']:.1%} | "
                f"{period['source_page']} |"
            )
        lines += [
            "",
            "## Instance comparison",
            "",
            f"- Instance modelled managed area: **{comparison['instance_modelled_area_ha']:,} ha**",
            f"- Official TSR THLB: **{comparison['official_thlb_ha']:,} ha**",
            f"- Proxy THLB: **{comparison['proxy_thlb_ha']:,} ha**",
            f"- Modelled area / official THLB: **{comparison['modelled_over_official_thlb']:.1%}**",
            f"- Proxy THLB / official THLB: **{comparison['proxy_over_official_thlb']:.1%}**",
            f"- Official THLB shortfall against modelled area: **{comparison['instance_thlb_shortfall_ha']:,} ha**",
            f"- Instance max 100-year harvest: **{comparison['instance_max_sustainable_m3_per_year']:,} m3/yr**",
            f"- Instance target: **{comparison['instance_harvest_target_m3_per_year']:,} m3/yr**",
            f"- Target capped: **{comparison['instance_target_capped']}**",
            "",
            "## Modelled area vs THLB",
            "",
        ]
        if diagnosis:
            lines += [
                f"- Official TSR THLB: **{diagnosis.get('official_thlb_ha', 0):,} ha**",
                f"- Proxy THLB input: **{diagnosis.get('proxy_thlb_input_ha', 0):,} ha**",
                f"- Proxy THLB inside all productive forest: **{diagnosis.get('thlb_inside_all_productive_forest_ha', 0):,} ha**",
                f"- Proxy THLB inside age >= 30 forest: **{diagnosis.get('thlb_inside_age30_plus_ha', 0):,} ha**",
                f"- Proxy THLB inside age >= 30 + BA >= 5 + live volume >= 1: **{diagnosis.get('thlb_inside_age30_ba5_vol1_ha', 0):,} ha**",
                f"- Instance modelled managed area: **{diagnosis.get('instance_managed_ha', 0):,} ha**",
                "",
            ]
        lines += [
            "The checkpoint-2 age/BA/volume filters are **not THLB netdown steps**.",
            "FEMIC's `initialize_aflb_land_base_records` docstring calls them",
            "AU/VDYP-only pruning, and the pipeline overview defines the model",
            "universe as the AFLB/CMFLB resultant with THLB carried as a treatment",
            "state. The instance's `managed_area_ha` is a modelled fragment area,",
            "not a THLB estimate.",
            "",
            "## Flags",
            "",
        ]
        lines += [f"- {flag}" for flag in index["flags"]] or ["- none"]
        lines += [
            "",
            "## Sources",
            "",
            f"- AAC rationale: `{index['documents']['rationale']}`",
            f"  {index['documents'].get('rationale_url')}",
            f"- Data package: `{index['documents']['data_package']}`",
            f"  {index['documents'].get('data_package_url')}",
            "",
        ]
        args.markdown.parent.mkdir(parents=True, exist_ok=True)
        args.markdown.write_text("\n".join(lines), encoding="utf-8")
    print(json.dumps(index, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
