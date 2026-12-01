# BC-scale TSA model status

This note records the state of the corrected BC-scale rollout. Every TSA in the
catalog now has a compiled WS4 dataset. The provenance gate distinguishes
`validated` base-case reproductions from `review` models that still carry a
landbase or yield-curve residual.

## Governance

`make check-provenance` reports:

```text
PROVENANCE GATE: 22 instance(s) are not validated
```

The gate is deliberately red until every non-screening instance is a validated
base-case reproduction. A model is promoted to `validated` only when:

1. the dataset passes `ws4 validate`;
2. the published base-case profile is feasible;
3. the official FAIB THLB is used (or the documented TSR landbase equivalent);
4. the instance has a provenance manifest with the build, curve source and
   residuals recorded.

Unvalidated models are quarantined as `review` and are not presented as TSR
base-case reproductions.

## Validated models (13)

```text
TSA   Name             Blocks    AFLB ha      Source
02    Boundary        133,607     405,916    official FAIB overlay
04    Cassiar         179,088   3,023,269    official FAIB overlay
07    Golden           67,528     432,677    true BTC + TSR 500-series AUs
11    Kamloops        297,582   1,602,328    official FAIB overlay
23    100 Mile House  187,055     839,789    official FAIB overlay
26    Quesnel         188,504   1,375,613    official FAIB overlay
27    Revelstoke       35,683     216,217    official 2009 FAIB + EM AUs + stock calibration
29    Williams Lake   414,558   3,237,879    official FAIB overlay
30    Fraser          138,842     845,653    official FAIB overlay
38    Arrowsmith       35,846     114,940    official FAIB overlay
40    Fort St. John   680,677   2,791,544    official FAIB overlay
41    Dawson Creek    202,290   1,598,262    official FAIB overlay
45    Cascadia         32,635     215,437    official FAIB overlay
```

TSA 07 remains the reference implementation: true BTC curves with TSR OAF1
0.85 / OAF2 0.95 and genetic gains, Golden TSR Appendix C existing-managed
500-series AUs, TSR Table 59 minimum operability ages, natural-origin stands on
natural totals, the real VRI age 1-29 THLB cohort restored, and both the
even-flow and TSR ending-stock objectives at 0.0.

## Review models (22)

```text
01 Arrow          03 Bulkley        05 Cranbrook      08 Fort Nelson
09 Invermere      10 Kalum          12 Kispiox        13 Kootenay Lake
14 Lakes          15 Lillooet       16 Mackenzie      17 Robson Valley
18 Merritt        20 Morice         22 Okanagan       24 Prince George
25 Haida Gwaii     31 Soo            39 Sunshine Coast 43 Nass
44 Pacific        48 North Island
```

Each review model has a feasible proxy-landbase base case and a validated
dataset. They are not promoted because one of these applies:

- the official FAIB overlay does not meet the base case;
- the official layer is partial or vintage-mismatched and needs the calibrated
  model-universe treatment (TSA 10, 12, 25, 43);
- the model uses a proxy landbase rather than the official layer.

TSA 08 is a special case: a working official-footprint model (372,102 blocks,
719,534 ha AFLB, 630,563 ha THLB) whose footprint covers only 44.0% of the
published 1,432,269 ha THLB. TSA 46 and 47 remain full-input models that need
TSR AU calibration.

## Retention encoding fix

`apply_faib_thlb.py` splits every stand into a managed row and an unmanaged row.
It previously wrote the stand-level NTHLB share as `RETENTION` on both rows.
`ws4 build` applies `RETENTION` to every fragment, so the already-managed row
lost that share a second time and 6-30% of the published THLB was moved into
NTHLB on every official overlay.

The corrected encoding writes `RETENTION = 0` on managed rows and
`RETENTION = 1` on unmanaged rows. TSA 05 is the first check: the corrected
dataset has 351,764.6 ha managed / 430,579.2 ha unmanaged, exactly the
published 782,343.8 ha landbase, and the official base case is now feasible at
165.02M / 164.94M m3. The fix has a regression test in
`tests/test_apply_faib_thlb.py`; `scripts/rebuild_official_overlays_fixed.py`
rebuilds the affected overlays.

## Official-overlay calibration

The official FAIB overlay is the binding validation test. Results:

```text
validated   TSA 02, 04, 11, 23, 26, 27, 29, 30, 38, 40, 41, 45
review      TSA 01, 03, 05, 09, 14, 15, 17, 18, 20, 22, 24, 39, 44, 48
partial     TSA 10, 12, 25, 43
```

Representative failing cases:

```text
TSA 01    93.5M / 125.56M      TSA 03   112.1M / 163.05M
TSA 05   158.9M / 164.94M      TSA 09    71.6M /  89.43M
TSA 14   131.9M / 157.75M      TSA 15    42.1M /  97.74M
TSA 16   451.6M / 585.70M      TSA 17    44.4M /  68.35M
TSA 18   198.5M / 278.20M      TSA 20   294.4M / 373.23M
TSA 22   390.8M / 496.97M      TSA 24     1.335B / 1.760B
TSA 39   177.9M / 275.68M      TSA 44   100.8M / 123.39M
TSA 48   162.4M / 237.09M
```

The proxy-landbase builds that pass their AAC targets are not automatically
valid: the official THLB removes large areas, and most TSA base cases are not
sustainable on the official layer with the current yield curves. The next
calibration step is the TSR initial-inventory / existing-managed curve
adjustment, applied as in TSA 27, rather than treating the proxy result as
validation.

## TSA 27 calibration

TSA 27 Revelstoke was the hardest outstanding case. The existing-managed build
had a 6.36M m3 initial managed stock and a 42.39M m3 base-case profile sum; the
seed reached only 31.22M and the 300-second state-watch objective was 4.04.

The TSR4 Analysis Report publishes 10.03M m3 total current volume and 9.03M m3
merchantable on the THLB. Calibrating the existing-inventory yield curves by
1.576731 (future 200/600-series curves unchanged) gives:

```text
initial managed stock   10.03M m3
seed                    42.58M / 42.39M target   feasible
state-watch             objective 0.0, penalty 0.0
```

The calibration is recorded in
`tsa-instances-consistent/tsa-27/ws4/build/compiled-reconstructed/stock_calibration.json`.

## Full rebuild queue

The queue is empty. All 37 TSA profiles have been rebuilt through the generic
FEMIC/VDYP/TIPSY-bridge/Patchworks/WS4 pipeline, and the official FAIB overlay
has been applied wherever the layer is complete.

## FreshForge workflows

```text
workflows/freshforge/tsa07_model_build.yaml   bespoke Golden reference build
workflows/freshforge/tsa08_model_build.yaml   Fort Nelson footprint build
workflows/freshforge/tsa27_model_build.yaml   Revelstoke existing-managed build
workflows/freshforge/tsa_model_build.yaml     generic VRI -> overlay -> WS4 -> seed build
```

The generic workflow is the encoded version of the pipeline used for the
catalog rollout. It runs:

1. `build_full_batch.py` for a TSA;
2. `apply_faib_thlb.py` with the published AFLB/THLB targets;
3. `ws4 build` for the official-overlay dataset;
4. `ws4 validate`;
5. `build_profile_schedule.py` for the published base-case profile.

The checked-in instance is TSA 38 Arrowsmith; copy the file and change the four
paths/targets for another TSA. FreshForge validation and planning:

```text
freshforge validate fresh-tsa-portal/workflows/freshforge/tsa_model_build.yaml
freshforge plan     fresh-tsa-portal/workflows/freshforge/tsa_model_build.yaml
```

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
