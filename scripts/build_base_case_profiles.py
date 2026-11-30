#!/usr/bin/env python3
"""Encode published TSR base-case harvest profiles for portal roll-out.

Profiles are stored as annual vectors on a 200-year horizon. Values are from
the latest AAC rationale in the TSR document registry; each profile records the
source page and URL. Segments may be stepwise or linear ramps.
"""

from __future__ import annotations

import json
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "data" / "tsr" / "base_case_profiles"
HORIZON = 200
PERIOD = 10

# (kind, start, end, value_a, value_b, label)
PROFILES = {
    "01": ("Arrow", "https://www.for.gov.bc.ca/ftp/HTS/external/!publish/Timber_Supply_Review/TSA/Arrow_01/TSR_2016/Ratiionale/arrow_tsa_rationale_2017.pdf", 11, [
        ("step", 0, 60, 506000, 506000, "initial"),
        ("step", 60, 200, 680000, 680000, "long-term"),
    ]),
    "02": ("Boundary", "https://www.for.gov.bc.ca/ftp/HTS/external/!publish/Timber_Supply_Review/TSA/Boundary_02/TSR_2011/AAC_Rationale/02tsra14.pdf", 12, [
        ("step", 0, 10, 700000, 700000, "initial"),
        ("step", 10, 80, 596000, 596000, "mid-term"),
        ("step", 80, 200, 806000, 806000, "long-term"),
    ]),
    "03": ("Bulkley", "https://www.for.gov.bc.ca/ftp/HTS/external/!publish/Timber_Supply_Review/TSA/Bulkley_03/TSR_2011/AAC_Rationale_2014/03tsra14.pdf", 14, [
        ("step", 0, 10, 849000, 849000, "initial"),
        ("step", 10, 200, 813480, 813480, "mid-term"),
    ]),
    "04": ("Cassiar", "https://www.for.gov.bc.ca/ftp/HTS/external/!publish/Timber_Supply_Review/TSA/Cassiar_04/TSR_2013/2015_Rationale/04tsra15.pdf", 12, [
        ("step", 0, 10, 196000, 196000, "initial"),
        ("step", 10, 200, 164000, 164000, "long-term"),
    ]),
    "05": ("Cranbrook", "https://www.for.gov.bc.ca/ftp/HTS/external/!publish/Timber_Supply_Review/TSA/Cranbrook_05/TSR_2015/AAC%20Rationale%202017/05tsra_2017.pdf", 13, [
        ("step", 0, 200, 824700, 824700, "even-flow"),
    ]),
    "07": ("Golden", "https://www.for.gov.bc.ca/ftp/HTS/external/!publish/Timber_Supply_Review/TSA/Golden_07/TSR_2009/AAC_Rationale/07ts10ra.pdf", 10, [
        ("step", 0, 200, 513000, 513000, "even-flow"),
    ]),
    "08": ("Fort Nelson", "https://www.for.gov.bc.ca/ftp/HTS/external/!publish/Timber_Supply_Review/TSA/Fort_Nelson_08/TSR_2006/AAC_Rationale/08ts06ra.pdf", 12, [
        ("step", 0, 200, 3163000, 3163000, "even-flow"),
    ]),
    "09": ("Invermere", "https://www.for.gov.bc.ca/ftp/HTS/external/!publish/Timber_Supply_Review/TSA/Invermere_09/TSR_2017/AAC_Rationale_2017/09ts2017ra.pdf", 12, [
        ("step", 0, 200, 447158, 447158, "even-flow"),
    ]),
    "10": ("Kalum", "https://www.for.gov.bc.ca/ftp/HTS/external/!publish/Timber_Supply_Review/TSA/Kalum_10/TSR_2011/AAC_Rationale/10ts11ra.pdf", 10, [
        ("step", 0, 20, 436884, 436884, "initial"),
        ("step", 20, 30, 393196, 393196, "first 10% decline"),
        ("step", 30, 90, 353876, 353876, "mid-term"),
        ("step", 90, 200, 421226, 421226, "long-term"),
    ]),
    "11": ("Kamloops", "https://www.for.gov.bc.ca/ftp/HTS/external/!publish/Timber_Supply_Review/TSA/Kamloops_11/TSR_2014/Rationale_2016/11tsra2016_2.pdf", 13, [
        ("step", 0, 10, 2500000, 2500000, "initial"),
        ("step", 10, 40, 1780000, 1780000, "mid-term"),
        ("step", 40, 100, 2000000, 2000000, "recovery"),
        ("step", 100, 200, 2100000, 2100000, "long-term"),
    ]),
    "12": ("Kispiox", "https://www.for.gov.bc.ca/ftp/HTS/external/!publish/Timber_Supply_Review/TSA/Kispiox_12/TSR_2007/AAC_Rationale/12ts07ra.pdf", 12, [
        ("step", 0, 50, 977000, 977000, "initial"),
        ("step", 50, 60, 903000, 903000, "first reduction"),
        ("step", 60, 80, 812000, 812000, "second reduction"),
        ("step", 80, 200, 729000, 729000, "long-term"),
    ]),
    "13": ("Kootenay Lake", "https://www.for.gov.bc.ca/ftp/HTS/external/!publish/Timber_Supply_Review/TSA/Kootenay_Lake_13/TSR_2010/AAC_Rationale/13ts10ra.pdf", 9, [
        ("step", 0, 20, 645000, 645000, "initial"),
        ("step", 20, 30, 600000, 600000, "transition"),
        ("step", 30, 200, 544000, 544000, "long-term"),
    ]),
    "14": ("Lakes", "https://www.for.gov.bc.ca/ftp/HTS/external/!publish/Timber_Supply_Review/TSA/Lakes_14/TSR_2018/Rationale_2019/Final_published_Dec_17/14tsra_2019.pdf", 9, [
        ("step", 0, 10, 800000, 800000, "live + dead"),
        ("step", 10, 60, 475000, 475000, "mid-term"),
        ("step", 60, 200, 900000, 900000, "long-term"),
    ]),
    "15": ("Lillooet", "https://www.for.gov.bc.ca/ftp/HTS/external/!publish/Timber_Supply_Review/TSA/Lillooet_15/TSR_2009/AAC_Rationale/15ts09ra.pdf", 13, [
        ("step", 0, 60, 635900, 635900, "initial"),
        ("linear", 60, 110, 635900, 379920, "decline"),
        ("step", 110, 200, 379920, 379920, "long-term"),
    ]),
    "16": ("Mackenzie", "https://www.for.gov.bc.ca/ftp/HTS/external/!publish/Timber_Supply_Review/TSA/Mackenzie_16/TSR_2012/Rationale_2014/16tsra14_amended.pdf", 15, [
        ("step", 0, 15, 3050000, 3050000, "initial"),
        ("step", 15, 60, 2510000, 2510000, "mid-term"),
        ("step", 60, 200, 3050000, 3050000, "long-term"),
    ]),
    "17": ("Robson Valley", "https://www.for.gov.bc.ca/ftp/HTS/external/!publish/Timber_Supply_Review/TSA/Robson_Valley_17/TSR_2012/Rationale_2014/17tsra14.pdf", 12, [
        ("step", 0, 5, 480000, 480000, "initial"),
        ("linear", 5, 25, 480000, 290000, "decline"),
        ("step", 25, 50, 290000, 290000, "mid-term"),
        ("linear", 50, 100, 290000, 350000, "recovery"),
        ("step", 100, 200, 350000, 350000, "long-term"),
    ]),
    "18": ("Merritt", "https://www.for.gov.bc.ca/ftp/HTS/external/!publish/Timber_Supply_Review/TSA/Merritt_18/TSR_2015/AAC_Rationale_2016/merritt_tsa_rationale.pdf", 11, [
        ("step", 0, 50, 1160000, 1160000, "initial"),
        ("step", 50, 80, 1340000, 1340000, "recovery"),
        ("step", 80, 200, 1500000, 1500000, "long-term"),
    ]),
    "20": ("Morice", "https://www.for.gov.bc.ca/ftp/HTS/external/!publish/Timber_Supply_Review/TSA/Morice_20/TSR_2013/Rationale_2015/20ts15ra.pdf", 14, [
        ("step", 0, 5, 2165000, 2165000, "initial"),
        ("step", 5, 60, 1600000, 1600000, "mid-term"),
        ("step", 60, 200, 1960000, 1960000, "long-term"),
    ]),
    "22": ("Okanagan", "https://www.for.gov.bc.ca/ftp/HTS/external/!publish/Timber_Supply_Review/TSA/Okanagan_22/TSR_2012/Rationale_2012/22ts12ra.pdf", 10, [
        ("step", 0, 10, 3355000, 3355000, "initial"),
        ("step", 10, 60, 2354000, 2354000, "mid-term"),
        ("step", 60, 200, 2469400, 2469400, "long-term"),
    ]),
    "24": ("Prince George", "https://www.for.gov.bc.ca/ftp/HTS/external/!publish/Timber_Supply_Review/TSA/Prince_George_24/TSR_2015/2017_Rationale/prince_george_tsa_rationale_2017.pdf", 21, [
        ("step", 0, 10, 10100000, 10100000, "initial"),
        ("step", 10, 65, 6100000, 6100000, "mid-term"),
        ("step", 65, 200, 9800000, 9800000, "long-term"),
    ]),
    "25": ("Haida Gwaii", "https://www.for.gov.bc.ca/ftp/HTS/external/!publish/Timber_Supply_Review/TSA/Haida_Gwaii_(Queen_Charlotte)_25/TSR_2019/2020_Rationale_Final/HG_MU_ra_2020.pdf", 12, [
        ("step", 0, 90, 452200, 452200, "initial"),
        ("step", 90, 200, 503300, 503300, "second level"),
    ]),
    "27": ("Revelstoke", "https://www.for.gov.bc.ca/ftp/HTS/external/!publish/Timber_Supply_Review/TSA/Revelstoke_27/TSR_2010/Rationale/27ts11ra.pdf", 10, [
        ("step", 0, 10, 207000, 207000, "initial"),
        ("linear", 10, 50, 207000, 135900, "decline"),
        ("linear", 50, 100, 135900, 240500, "recovery"),
        ("step", 100, 200, 240500, 240500, "long-term"),
    ]),
    "29": ("Williams Lake", "https://www.for.gov.bc.ca/ftp/HTS/external/!publish/Timber_Supply_Review/TSA/Williams_Lake_29/TSR_2013/2015_Rationale/29ts15ra1.pdf", 45, [
        ("step", 0, 10, 3400000, 3400000, "initial"),
        ("step", 10, 60, 1420500, 1420500, "mid-term"),
        ("step", 60, 200, 2994000, 2994000, "long-term"),
    ]),
    "30": ("Fraser", "https://www.for.gov.bc.ca/ftp/HTS/external/!publish/Timber_Supply_Review/TSA/Fraser_30/TSR_2013/Rationale_final/30tsra2016.pdf", 10, [
        ("step", 0, 200, 1260000, 1260000, "even-flow"),
    ]),
    "31": ("Soo", "https://www.for.gov.bc.ca/ftp/HTS/external/!publish/Timber_Supply_Review/TSA/Soo_31/TSR_2011/AAC_Rationale/31tsra11.pdf", 31, [
        ("step", 0, 60, 503000, 503000, "revised base case initial"),
        ("step", 60, 75, 555000, 555000, "revised base case step"),
        ("step", 75, 130, 585000, 585000, "revised base case step"),
        ("step", 130, 200, 612000, 612000, "revised base case long-term"),
    ]),
    "38": ("Arrowsmith", "https://www.for.gov.bc.ca/ftp/HTS/external/!publish/Timber_Supply_Review/TSA/Arrowsmith_38/TSR_2015/Rationale_2018/38tsra2018_signed.pdf", 11, [
        ("step", 0, 10, 420000, 420000, "initial"),
        ("step", 10, 140, 392000, 392000, "mid-term"),
        ("step", 140, 200, 399000, 399000, "long-term"),
    ]),
    "39": ("Sunshine Coast", "https://www.for.gov.bc.ca/ftp/HTS/external/!publish/Timber_Supply_Review/TSA/Sunshine_Coast_39/TSR_2012/AAC_Rationale/39tsra12.pdf", 9, [
        ("step", 0, 100, 1363000, 1363000, "initial"),
        ("linear", 100, 150, 1363000, 1404000, "recovery"),
        ("step", 150, 200, 1404000, 1404000, "long-term"),
    ]),
    "40": ("Fort St. John", "https://www.for.gov.bc.ca/ftp/HTS/external/!publish/Timber_Supply_Review/TSA/Fort_St_John_40/TSR_2015/Rationale_2018/ft_st_john_tsa_rationale_2018.pdf", 13, [
        ("step", 0, 30, 2115000, 2115000, "initial"),
        ("linear", 30, 70, 2115000, 1800000, "deciduous decline"),
        ("step", 70, 200, 1800000, 1800000, "long-term"),
    ]),
    "41": ("Dawson Creek", "https://www.for.gov.bc.ca/ftp/HTS/external/!publish/Timber_Supply_Review/TSA/Dawson_Creek_41/TSR_2011/AAC%20Rationale_2014/41tsra14.pdf", 12, [
        ("step", 0, 60, 1860000, 1860000, "initial"),
        ("step", 60, 70, 1674000, 1674000, "first reduction"),
        ("step", 70, 80, 1506600, 1506600, "second reduction"),
        ("step", 80, 90, 1355940, 1355940, "third reduction"),
        ("step", 90, 200, 1233000, 1233000, "long-term"),
    ]),
    "43": ("Nass", "https://www.for.gov.bc.ca/ftp/HTS/external/!publish/Timber_Supply_Review/TSA/Nass_43/TSR_2002/RAT_FIN/43ts02ra_final.pdf", 13, [
        ("step", 0, 10, 820000, 820000, "initial"),
        ("step", 10, 20, 738000, 738000, "decline"),
        ("step", 20, 30, 664200, 664200, "decline"),
        ("step", 30, 40, 597780, 597780, "decline"),
        ("step", 40, 50, 538002, 538002, "decline"),
        ("step", 50, 60, 484202, 484202, "decline"),
        ("step", 60, 70, 435782, 435782, "decline"),
        ("step", 70, 200, 407000, 407000, "long-term"),
    ]),
    "44": ("Pacific", "https://www.for.gov.bc.ca/ftp/HTS/external/!publish/Timber_Supply_Review/TSA/Pacific_44/Rationale_2017/44tsra_2017.pdf", 15, [
        ("step", 0, 10, 688245, 688245, "initial"),
        ("step", 10, 20, 630080, 630080, "second level"),
        ("step", 20, 200, 612250, 612250, "long-term"),
    ]),
    "48": ("North Island", "https://www2.gov.bc.ca/assets/gov/farming-natural-resources-and-industry/forestry/stewardship/forest-analysis-inventory/tsr-annual-allowable-cut/48ts_ra_2024.pdf", 17, [
        ("step", 0, 10, 1323100, 1323100, "base case + committed volume"),
        ("step", 10, 30, 1248100, 1248100, "base case"),
        ("step", 30, 200, 1170000, 1170000, "long-term"),
    ]),
}


def _fill(kind: str, start: int, end: int, a: float, b: float) -> list[float]:
    n = max(0, min(end, HORIZON) - start)
    if n == 0:
        return []
    if kind == "linear":
        return [a + (b - a) * i / max(1, n - 1) for i in range(n)]
    return [a] * n


def _profile(code: str) -> dict:
    if code == "45":
        arrays = []
        for segments in (
            [("step", 0, 20, 101420, 101420, ""), ("step", 20, 40, 91570, 91570, ""),
             ("step", 40, 60, 82440, 82440, ""), ("step", 60, 195, 76000, 76000, ""),
             ("step", 195, 200, 78470, 78470, "")],
            [("step", 0, 150, 59345, 59345, ""), ("step", 150, 200, 61130, 61130, "")],
            [("step", 0, 170, 55190, 55190, ""), ("step", 170, 200, 58790, 58790, "")],
            [("step", 0, 15, 126070, 126070, ""), ("step", 15, 30, 113770, 113770, ""),
             ("step", 30, 200, 102830, 102830, "")],
        ):
            arr = []
            for seg in segments:
                arr.extend(_fill(*seg[:5]))
            arrays.append(arr[:HORIZON])
        vals = [round(sum(a[i] for a in arrays), 3) for i in range(HORIZON)]
        meta = ("Cascadia", "https://www.for.gov.bc.ca/ftp/HTS/external/!publish/Timber_Supply_Review/TSA/Cascadia_45/AAC_Rationale/45tsra_2020.pdf", 10)
    else:
        meta = PROFILES[code]
        vals = []
        for seg in meta[3]:
            vals.extend(_fill(*seg[:5]))
        vals = vals[:HORIZON]
    return {
        "tsa_code": code,
        "tsa_name": meta[0],
        "source_url": meta[1],
        "source_page": meta[2],
        "horizon_years": HORIZON,
        "period_width": PERIOD,
        "annual_m3": [round(v, 3) for v in vals],
    }


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for code in sorted(set(PROFILES) | {"45"}):
        p = _profile(code)
        (OUT / f"tsa-{code}.json").write_text(json.dumps(p, indent=2) + "\n")
        targets = []
        for period in range(HORIZON // PERIOD):
            total = sum(p["annual_m3"][period * PERIOD : (period + 1) * PERIOD])
            targets.append(
                {
                    "account": "product.HarvestedVolume.managed.Total.CC",
                    "period": period + 1,
                    "period_width": PERIOD,
                    "minimum": round(total, 3),
                    "maximum": round(total * 1.02, 3),
                    "min_weight": 1.0,
                    "max_weight": 1.0,
                    "shape": "non_linear",
                }
            )
        ws4 = ROOT.parent / "tsa-instances-consistent" / f"tsa-{code}" / "ws4" / "targets"
        ws4.mkdir(parents=True, exist_ok=True)
        (ws4 / "base_case.yaml").write_text(yaml.safe_dump({"targets": targets}, sort_keys=False))
        (ws4 / "base_case_profile.csv").write_text(
            "offset,annual_m3\n" + "".join(f"{i},{v}\n" for i, v in enumerate(p["annual_m3"]))
        )
        (ws4 / "base_case_source.json").write_text(json.dumps(p, indent=2) + "\n")
        print(code, p["tsa_name"], round(sum(p["annual_m3"]) / 1_000_000, 1), "Mm3")


if __name__ == "__main__":
    main()
