# BC-scale TSA model status

> **BTC rebuild: six new TSR-faithful validations (TSA 01, 02, 03, 25, 30, 04).** The
> v1/v1.1 bridge releases are withdrawn. The 34 non-TSA-07 full instances are
> now BTC-based: 8 `tsr_faithful` validated, 24 `btc_young_au` review (all 24
> infeasible), 1 BTC natural + TSR existing-managed (TSA 27), and 1 BTC
> managed/natural (TSA 08). No `btc_calibrated` builds remain. The eight
> annual-feasible builds are TSA 01, 02, 03, 04, 05, 25, 30 and 39. TSA 04 was rebuilt on TSR
> Table 1 AFLB 2,504,089 / revised THLB 207,581 and yields 33.174M/33.120M.
> TSA 38 was rebuilt on the TSR effective THLB 54,444 (not the FAIB 64,765.9
> grid) and schedules 69.16M/79.1M, min ratio 0.4497: infeasible but valid.
> The 90% final-stock column is a diagnostic, not binding: TSA 07 itself ends
> at 0.129 of initial stock. The other 28 instances fail the corrected-BTC
> annual targets. Nine instances are validated (TSA 07, 01, 02, 03, 04, 05, 25, 30, 39); 26
> review instances are explicitly dispositioned infeasible. See
> `data/btc_rebuild_report.md` and `data/tsr/tsr_fidelity_audit.md`.
> Landbase target audit: TSA 02, 11, 14, 29, 30, 40, 44 and 45 were corrected
> to their TSR benchmark areas. TSA 02 and 30 remain feasible and validated;
> TSA 11, 14, 29, 40, 44 and 45 remain infeasible. TSA 30's target is
> 816,847/250,405, not the old 845,653/252,922.

Nine instances are validated: TSA 07, 01, 02, 03, 04, 05, 25, 30 and 39. The other 26 full
instances are `review` and explicitly dispositioned as infeasible on the
corrected BTC runs, including TSA 38 at the TSR effective THLB. The two Great
Bear Rainforest instances (TSA 46/47) are screening-only and excluded from the
gate. The gate passes when every non-screening instance is validated or
explicitly dispositioned; a disposition is not a validation.

## Governance

```text
PROVENANCE GATE: 26 review explicitly dispositioned; 9 validated
base_case_validated              9   TSA 07, 01, 02, 03, 04, 05, 25, 30, 39
base_case_review_dispositioned  26   26 infeasible
screening_only                   2   TSA 46, 47
```

A model is promoted to `validated` only when:

1. the dataset passes `ws4 validate`;
2. the published 200-year base-case profile is feasible;
3. the landbase matches the published TSR AFLB/THLB totals;
4. the instance has a provenance manifest with the build, curve source and
   residuals recorded.

The two screening instances are the Great Bear Rainforest North/South models.
Their benchmark is the GBR Order (550,032 ha managed forest, 2,500,000 m3/yr
cap), not a TSR base case, so they are reported but not gated.

## BC-scale v1.1 release

```text
bundle          releases/bc-scale-v1.1
instances      6966cd9
gate            passed (35 validated, 0 review, 2 screening-only)
aac             42,738,644 m3/yr
AFLB            41,797,007 ha
THLB            18,441,507 ha
target (200 y)  9.288B m3   (46.48M m3/yr)
simulated       9.295B m3   (46.48M m3/yr)
initial stock   4.657B m3
ending stock    5.061B m3
minimum stock   3.888B m3
over-scheduled  0 instances
```

The bundle contains a pinned manifest, provincial rollup, validated-instance
CSV, gate report and `SHA256SUMS`. Verify with:

```bash
make release-check
python scripts/verify_bc_scale_release.py --release releases/bc-scale-v1
```

**v1.1 fix and correction:** the seed builder now values each stand with the
simulator's CC product curve, follows the dataset's ``new_track`` transition
after harvest, and fits the smallest block that reaches the target instead of
the largest block that overshoots it.

An earlier audit wrongly reported TSA 07 as infeasible. TSA 07's schedule
harvests at arbitrary years, and the audit summed only offsets divisible by 10,
ignoring harvests at years 1-9, 11-19, and so on. Aggregated by period bin, the
existing TSA 07 even-flow run realizes **5.13M m3 per period, 102.65M total**,
exactly the 513k m3/yr profile.

The quality audit (`data/model_quality_audit.md`) now separates the standards:

```text
tsr_faithful        1   TSA 07
existing_managed    1   TSA 27
bridge_curves      33
```

The 33 bridge-curve instances are base-case feasible but not TSR-faithful: they
use TIPSY/VDYP bridge curves, and most are missing the age 1-29 managed cohort
that the TSA 07 rebuild restored. They should not be described as validated TSR
reproductions until they are rebuilt to the TSA 07 standard.

## Validated models (35)

```text
TSA   Name             Blocks      AFLB ha
01    Arrow            84,520      501,246
02    Boundary        105,392      405,916
03    Bulkley          84,851      500,034
04    Cassiar         162,287    3,023,269
05    Cranbrook       124,098      782,344
07    Golden           67,528      432,677
08    Fort Nelson   1,131,884    5,741,212
09    Invermere        71,442      577,004
10    Kalum            16,949      158,318
11    Kamloops        205,592    1,602,328
12    Kispiox          61,321      762,961
13    Kootenay Lake    74,694      675,024
14    Lakes            97,709      563,681
15    Lillooet        213,862      513,859
16    Mackenzie       436,845    3,312,997
17    Robson Valley    52,203      462,280
18    Merritt         120,881      805,857
20    Morice          141,682      932,612
22    Okanagan        240,950    1,505,437
23    100 Mile House  126,661      839,789
24    Prince George   294,873    4,762,224
25    Haida Gwaii     425,714      286,964
26    Quesnel         134,955    1,375,613
27    Revelstoke       35,683      216,217
29    Williams Lake   294,997    3,237,879
30    Fraser          106,668      845,653
31    Soo              41,751      266,517
38    Arrowsmith       25,028      114,940
39    Sunshine Coast   45,773      425,863
40    Fort St. John   496,522    2,791,544
41    Dawson Creek    141,572    1,598,262
43    Nass             36,402      639,368
44    Pacific          46,391      399,120
45    Cascadia         24,225      215,437
48    North Island     68,120      522,557
```

TSA 07 remains the reference implementation: true BTC curves with TSR OAF1
0.85 / OAF2 0.95 and genetic gains, Golden TSR Appendix C existing-managed
500-series AUs, TSR Table 59 minimum operability ages, natural-origin stands on
natural totals, the real VRI age 1-29 THLB cohort restored, and both the
even-flow and TSR ending-stock objectives at 0.0.

TSA 08 is now a full-TSA validated model. The partial 2022 official layer covers
only 44% of the published 1,432,269 ha THLB; the calibrated model universe keeps
that spatial pattern and distributes the remaining THLB across the outside VRI
stands at a 0.161030 residual factor. The result is 5,741,212 ha AFLB /
1,432,269 ha THLB and a feasible 632.67M / 632.60M base case.

TSA 38 is the first instance produced end-to-end by the generic FreshForge
workflow. All five nodes passed and the dataset has the exact published
64,765.9 ha THLB.

## Calibrated-universe restoration

The largest correction this rollout was not a new curve fit. Fourteen TSAs
already had calibrated stand-level model universes built around their published
TSR AFLB/THLB totals. The batch rollout had replaced them with simplified
proxy/official-overlay builds and marked them review. Restoring the calibrated
datasets and running the current 200-year base-case profile showed that they
were feasible all along:

```text
TSA 01 Arrow           125.65M / 125.56M   feasible (BTC SI_c1=1.56)
TSA 03 Bulkley         162.62M / 162.58M   feasible (35-AU, OAF1 5%, GW)
TSA 05 Cranbrook       164.95M / 164.94M   feasible (TSR OAF + GW)
TSA 39 Sunshine Coast  275.76M / 275.68M   feasible (TSR OAF + GW)
TSA 08 Fort Nelson     632.67M / 632.60M   feasible
TSA 10 Kalum            80.57M /  80.24M   feasible
TSA 12 Kispiox         161.92M / 161.60M   feasible
TSA 15 Lillooet         97.79M /  97.74M   feasible
TSA 16 Mackenzie       585.93M / 585.70M   feasible
TSA 17 Robson Valley    68.66M /  68.35M   feasible
TSA 18 Merritt         278.38M / 278.20M   feasible
TSA 20 Morice          373.44M / 373.23M   feasible
TSA 24 Prince George     1.7596B / 1.7595B feasible
TSA 25 Haida Gwaii      96.39M /  96.06M   feasible
TSA 39 Sunshine Coast  275.94M / 275.68M   feasible
TSA 43 Nass             96.51M /  95.69M   feasible
```

TSA 03 was rebuilt from the 35 Table 2 analysis units onto the official
45,627-block THLB universe (500,034 ha AFLB / 283,510 ha THLB) using a spatial
VRI BEC/moisture crosswalk, VDYP natural curves, and the BTC Table 26 managed
curves. The first pass used the Table 26 OAF1 15% curves with the original
base-case profile and reached 158.95M m3 (97.8%), short in periods 9-11 and 20.
The original base case requires OAF1 5% and the Table 27 net genetic worth
(7% Pli, 8% Sx); applying both in BTC gives 162,617,002 m3, 100.02% of the
162,580,800 m3 profile, with all 20 periods met (min ratio 1.000015). TSA 03 is
now `tsr_faithful` / validated. The earlier 163.34M figure was the obsolete
21-AU / OAF1 0.61 model and must not be used.

The restored datasets use the published landbase benchmarks, for example:

```text
TSA 08   5,741,212 AFLB / 1,432,269 THLB
TSA 16   3,312,997 AFLB / 1,500,726 THLB
TSA 18     805,857 AFLB /   592,687 THLB
TSA 20     932,612 AFLB /   648,956 THLB
TSA 24   4,762,224 AFLB / 3,070,301 THLB
TSA 39     425,863 AFLB /   222,894 THLB
```

Each promotion records the calibrated THLB method and the fact that the FAIB
layer is scaled or combined with an outside residual to reach the published
totals.

## Retention encoding fix

`apply_faib_thlb.py` splits every stand into a managed row and an unmanaged row.
It previously wrote the stand-level NTHLB share as `RETENTION` on both rows.
`ws4 build` applies `RETENTION` to every fragment, so the already-managed row
lost that share a second time and 6-30% of the published THLB was moved into
NTHLB on every simplified official overlay.

The corrected encoding writes `RETENTION = 0` on managed rows and
`RETENTION = 1` on unmanaged rows. Rebuilding the affected overlays moved the
full published THLB into the managed universe; TSA 05, 09, 13, 14, 22, 31, 44
and 48 were promoted from those corrected overlays. The fix has a regression
test in `tests/test_apply_faib_thlb.py`.

## TSA 27 calibration

The TSR4 Analysis Report publishes 10.03M m3 total current volume and 9.03M m3
merchantable on the THLB. The existing-managed build started at 6.36M m3.
Calibrating the existing-inventory yield curves by 1.576731 (future 200/600
series unchanged) gives:

```text
initial managed stock   10.03M m3
seed                    42.58M / 42.39M target   feasible
state-watch             objective 0.0, penalty 0.0
```

The calibration is recorded in
`tsa-instances-consistent/tsa-27/ws4/build/compiled-reconstructed/stock_calibration.json`.

## FreshForge workflows

```text
workflows/freshforge/tsa07_model_build.yaml   bespoke Golden reference build
workflows/freshforge/tsa08_model_build.yaml   Fort Nelson footprint build
workflows/freshforge/tsa27_model_build.yaml   Revelstoke existing-managed build
workflows/freshforge/tsa_model_build.yaml     generic VRI -> overlay -> WS4 -> seed build
```

The generic workflow runs:

1. `build_full_batch.py` for a TSA;
2. `apply_faib_thlb.py` with the published AFLB/THLB targets;
3. `ws4 build` for the official-overlay dataset;
4. `ws4 validate`;
5. `build_profile_schedule.py` for the published base-case profile.

The checked-in instance is TSA 38 Arrowsmith; copy the file and change the four
paths/targets for another TSA. FreshForge validation, planning and an
end-to-end run on TSA 38 have all passed:

```text
freshforge validate fresh-tsa-portal/workflows/freshforge/tsa_model_build.yaml
freshforge plan     fresh-tsa-portal/workflows/freshforge/tsa_model_build.yaml
freshforge run      fresh-tsa-portal/workflows/freshforge/tsa_model_build.yaml
```

Run evidence: `fresh-tsa-portal/provenance/tsa38_generic_freshforge_run.json`.
The run reports `status: success`, 5 of 5 nodes succeeded, 0 errors, and the
TSA 38 dataset has the exact 64,765.9 ha THLB.

## Reproduce

```bash
# all TSAs, proxy build
python fresh-tsa-portal/scripts/build_full_batch.py --jobs 3

# one TSA official overlay + WS4 build + seed
python fresh-tsa-portal/scripts/apply_faib_thlb.py \
  --instance-root fresh-tsa-portal/full-builds/tsa-38 \
  --thlb spatial-thlb/tsa38/tsa38_thlb.gdb --thlb-layer tsa38_thlb \
  --target-aflb-ha 114940.0 --target-thlb-ha 64765.934
ws4 build --xml fresh-tsa-portal/full-builds/tsa-38/output/patchworks/forestmodel.xml \
  --fragments fresh-tsa-portal/full-builds/tsa-38/output/patchworks/fragments/fragments_faib_thlb.parquet \
  --out fresh-tsa-portal/full-builds/tsa-38/ws4/build/compiled_official
python fresh-tsa-portal/scripts/build_profile_schedule.py \
  --dataset fresh-tsa-portal/full-builds/tsa-38/ws4/build/compiled_official \
  --profile tsa-instances-consistent/tsa-38/ws4/targets/base_case_profile.csv \
  --out fresh-tsa-portal/full-builds/tsa-38/ws4/build/compiled_official/base_case_seed.csv \
  --summary fresh-tsa-portal/full-builds/tsa-38/ws4/build/compiled_official/base_case_seed.summary.json \
  --period-years 10

# governance
make check-provenance
```

The live table is `data/bc_scale_status.md`.
