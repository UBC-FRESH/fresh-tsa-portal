# TSA 26 TSR metadata index

Official TSR facts and portal-instance cross-check.

## Land base

- Total TSA area: **2,077,293 ha** (page 15)
- CFMLB: **1,375,613 ha** (page 15)
- THLB: **1,020,699 ha** (74.2% of CFMLB; page 15)
- 2017 AAC: **2,607,000 m3/yr** (page 5)
- Current AAC: **2,537,081 m3/yr** effective 2024-09-01

## Base-case harvest flow

| Period | Years | Harvest (m3/yr) | Share of initial | Source page |
|---|---:|---:|---:|---:|
| initial salvage phase | 0-5 | 4,000,000 | 100.0% | 13 |
| mid-term | 5-70 | 1,617,000 | 40.4% | 13 |
| long-term | 70-long term | 2,139,000 | 53.5% | 42 |

## Instance comparison

- Instance managed area: **402,275.76 ha**
- Official THLB: **1,020,699 ha**
- Instance / official THLB: **39.4%**
- THLB shortfall: **618,423.2 ha**
- Instance max 100-year harvest: **1,699,545.267 m3/yr**
- Instance target: **1,665,554.361 m3/yr**
- Target capped: **True**

## Flags

- instance THLB is below 80% of the official TSR THLB
- instance harvest target is capped

## Why the THLB is low

A 40 m raster cross-check of the Proxy THLB against VRI productive forest gives:

| Check | THLB overlap (ha) |
|---|---:|
| Official 2017 TSR THLB | 1,020,699 |
| Proxy THLB input for the instance | 728,395 |
| Proxy THLB inside all productive forest | 690,900 |
| Proxy THLB inside age >= 30 forest | 440,333 |
| Proxy THLB inside age >= 30 + basal area >= 5 + live volume >= 1 | 415,566 |
| Instance managed area | 402,276 |

Two losses compound:

1. The Proxy THLB layer is about **71%** of the official TSR THLB.
2. FEMIC's legacy checkpoint-2 filter (`PROJ_AGE_1 >= 30`,
   `BASAL_AREA >= 5`, `LIVE_STAND_VOLUME_125 >= 1`) removes young and
   low-volume stands that are still in the official THLB. That filter alone
   takes the overlap from 690,900 ha to 415,566 ha.

The Quesnel TSA is post-MPB and has a large young/regenerating land base. Those
stands are not immediately merchantable but they grow into the 100-year
forecast. Dropping them at checkpoint 2 makes the operable area too small from
the start and is the main reason the instance cannot approach the official AAC.

The TSR data package explicitly excludes tree farm licences, woodlots,
community forests, and First Nations woodland from the TSA THLB. Our
`man_unit == "Quesnel TSA"` filter matches that definition; summing every
management unit in the bounding box is not the TSA THLB.

**Next build change:** start the AFLB from
`initialize_aflb_land_base_records` (or set the checkpoint-2 thresholds to
zero) and let the yield bridge assign curves to young stands, instead of
dropping them permanently. Then re-run the Proxy THLB split and compare the
managed area with the official 1,020,699 ha.

## Sources

- AAC rationale: `/srv/shared-data/gep/ws4/tsr-quesnel/corpus/tsa/tsa_26/TSR_2015/AAC_Rationale_2017/quesnel_tsa_rationale.pdf`
  https://www.for.gov.bc.ca/ftp/HTS/external/!publish/Timber_Supply_Review/TSA/Quesnel_26/TSR_2015/AAC_Rationale_2017/quesnel_tsa_rationale.pdf
- Data package: `/srv/shared-data/gep/ws4/tsr-quesnel/corpus/tsa/tsa_26/TSR_2015/Data_Package/26ts15dp.pdf`
  https://www.for.gov.bc.ca/ftp/HTS/external/!publish/Timber_Supply_Review/TSA/Quesnel_26/TSR_2015/Data_Package/26ts15dp.pdf
