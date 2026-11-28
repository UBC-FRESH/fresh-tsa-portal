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

## Reconstructed TSR THLB

The reconstructed TSR land base is built from the 2015 Discussion Paper
Table 2 (PDF page 9), not from the Proxy THLB raster. The reconstructed
checkpoint is:

- GLB input: **2,076,679.3 ha** (2025 FADM boundary clip)
- Reconstructed AFLB: **1,374,999.3 ha** (TSR 1,375,613 ha; delta **-613.7 ha**)
- Reconstructed THLB: **1,020,086.3 ha** (TSR 1,020,699 ha; delta **-612.7 ha**, **-0.06%**)
- Execution mode: `reconstructed`
- Baseline signal: `checkpoint1_raw_glb_initialization`
- Steps: 23 (19 applied, 4 no-op milestones)
- Every Table 2 step's `net_removed_area_ha` equals the TSR unique-area-excluded marginal.
- The residual delta is the 2025 FADM boundary clip being 613.7 ha smaller than the TSR 2015 TSA boundary.

The current public source-layer acquisition is smoke-scale, so the recipe
uses explicit `aspatial_fallback` deductions with the TSR marginal areas.
The audit labels every such step; these are not presented as exact
fragment overlays. The reconstructed checkpoint is the land-base truth for
the next model-universe rebuild.

Artifacts:

- Recipe: `config/tsr/thlb_netdown.recipe.yaml`
- Audit: `config/tsr/thlb_reconstructed.audit.json`
- Benchmark: `config/tsr/thlb_reconstructed.benchmark.json`
- Status: `config/tsr/thlb_reconstructed.status.md`
- Checkpoint: `data/tsr/thlb_reconstructed_checkpoint.feather`
- AFLB restart: `data/tsr/aflb_checkpoint.feather`
- LHLB restart: `data/tsr/lhlb_checkpoint.feather`

## Rebuilt model universe

The Quesnel model universe is now rebuilt from the reconstructed AFLB, not
from the legacy checkpoint-2 filtered table:

- AFLB: **1,374,999.3 ha**
- THLB: **1,020,086.3 ha**
- NTHLB: **354,913.0 ha**
- THLB share: **74.19%** (TSR 74.2%)
- Stands: **204,114**
- AUs: **45** across **279** raw strata matched to **15** AU strata
- AU/curve coverage: **100%** (untreated, treated, unmanaged, managed curve ids)
- Missing site index: **16,662** stands / **139,461.9 ha**, filled with the stratum median

THLB is carried as `THLB_FACT`; `RETENTION = 1 - THLB_FACT` carries the
non-THLB share inside the same AFLB stand universe. This is the proportional
THLB interpretation, not a binary fragment split. The old 174k-fragment /
402k managed model is still the active WS4 instance; it must be rebuilt on
this model universe before its summary is replaced.

Artifacts:

- `output/tsa26_model_universe.gpkg`
- `output/tsa26_model_universe.feather`
- `output/tsa26_model_universe_summary.json`
- `output/tsa26_model_universe_summary.md`

## Instance comparison

Reconstructed WS4 instance:

- Modelled managed area: **1,020,086.29 ha**
- Official TSR THLB: **1,020,699 ha**
- Modelled area / official THLB: **99.94%**
- NTHLB: **354,913 ha**
- Instance max 100-year harvest: **4,604,591.811 m3/yr**
- Instance target: **2,537,081 m3/yr**
- Target capped: **False**
- Schedule: 81,678 blocks, feasible 100-year volume-paced even flow (greedy, not metaheuristic-optimized)

Legacy Proxy THLB comparison, before the rebuild:

- Legacy instance managed area: **402,275.76 ha**
- Proxy THLB: **728,395.01 ha**
- Legacy modelled area / official THLB: **39.4%**
- Proxy THLB / official THLB: **71.4%**
- Legacy THLB shortfall: **618,423.2 ha**

## Modelled area vs THLB

- Official TSR THLB: **1,020,699 ha**
- Proxy THLB input: **728,395 ha**
- Proxy THLB inside all productive forest: **690,900 ha**
- Proxy THLB inside age >= 30 forest: **440,333 ha**
- Proxy THLB inside age >= 30 + BA >= 5 + live volume >= 1: **415,566 ha**
- Legacy instance modelled managed area (before rebuild): **402,276 ha**

The checkpoint-2 age/BA/volume filters are **not THLB netdown steps**.
FEMIC's `initialize_aflb_land_base_records` docstring calls them
AU/VDYP-only pruning, and the pipeline overview defines the model
universe as the AFLB/CMFLB resultant with THLB carried as a treatment
state. The instance's `managed_area_ha` is a modelled fragment area,
not a THLB estimate.

The reconstructed result confirms the diagnosis: the official THLB is
reproducible to within 0.06% once the TSR Table 2 ladder is applied to a
boundary-clipped GLB. The old 402k modelled area was an integration loss in
the instance model, not a different THLB definition. The rebuilt WS4 instance
now reports **1,020,086.29 ha managed** and **354,913 ha NTHLB**.

## Flags

- the instance model still uses the Proxy THLB and has not yet been rebuilt on the reconstructed AFLB/THLB checkpoint
- proxy THLB is below 80% of the official TSR THLB
- instance harvest target is capped

## Sources

- AAC rationale: `/srv/shared-data/gep/ws4/tsr-quesnel/corpus/tsa/tsa_26/TSR_2015/AAC_Rationale_2017/quesnel_tsa_rationale.pdf`
  https://www.for.gov.bc.ca/ftp/HTS/external/!publish/Timber_Supply_Review/TSA/Quesnel_26/TSR_2015/AAC_Rationale_2017/quesnel_tsa_rationale.pdf
- Data package: `/srv/shared-data/gep/ws4/tsr-quesnel/corpus/tsa/tsa_26/TSR_2015/Data_Package/26ts15dp.pdf`
  https://www.for.gov.bc.ca/ftp/HTS/external/!publish/Timber_Supply_Review/TSA/Quesnel_26/TSR_2015/Data_Package/26ts15dp.pdf
- Discussion Paper (Table 2 land-base classification): `/srv/shared-data/gep/ws4/tsr-quesnel/corpus/tsa/tsa_26/TSR_2015/Discussion Paper/26tspdp_16_final.pdf`
  https://www.for.gov.bc.ca/ftp/HTS/external/!publish/Timber_Supply_Review/TSA/Quesnel_26/TSR_2015/Discussion_Paper/26tspdp_16_final.pdf
