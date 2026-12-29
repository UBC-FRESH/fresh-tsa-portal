# TSA model audit gate

Run in this order. Do not schedule, validate, or call anything infeasible until each
step passes. Each step needs a number and a source in the audit table.

## 1. THLB

- Confirm the documented **CFLB/CFMLB** and **THLB** from the current TSR rationale.
  Quote the page. Do not use a FAIB grid or attribute sum as the target.
- Separate:
  - documented base-case THLB;
  - official/current spatial THLB;
  - the model's calibrated THLB.
- If the model scales the official THLB to the documented THLB, record the scale and
  call it calibrated, not a polygon-level TSR THLB.
- Check that the model's managed area actually closes to the documented THLB.

## 2. Analysis units inside the THLB

- Compare the model's managed AU list and area distribution to the TSR AU table.
- Check that every large VRI stratum maps to the correct TSR AU by **stratum and SI
  level**, not by a coincidental numeric AU id.
- Flag:
  - AUs with area but no TSR feature/curve match;
  - one TSR AU carrying several unrelated VRI strata;
  - VRI AU codes folded into a TSR AU with the wrong `stratum_code`.
- A correct THLB total with a wrong AU assignment still produces a wrong model.

## 3. Yield curves inside each AU

- Compare, at ages 50/100/150:
  - the TSR/TIPSY curve (`Yield`, `GrossYield`, `Height`);
  - the original TIPSY output;
  - the BTC output;
  - the compiled WS4 curve.
- Compare height as well as volume. If height is low, it is a growth/SI problem,
  not a merchantable-volume definition.
- Check the input SI the BTC run actually used (`fd_si`, `at_si`, species table),
  OAF1/OAF2, density, and regeneration assumption.
- Pass gate: area-weighted BTC/TSR volume ratio >= 0.90 at age 100, and height
  matches. If it is below that, stop and fix the curves before any harvest run.

## 4. Treatments, eligibility, operability

- Check treatment `begin` ages, `new_track` transitions, and that harvested stands
  regrow on the intended managed curve.
- Check operability/eligibility flags against the TSR assumptions.
- Check the young 1-29 cohort is in the managed existing cohorts, not silently
  excluded or assigned to an untreated curve.

## 5. Optimization scenario

- Use the TSA 07 resident `state-watch` path
  (`ws4-public-demo`, `CandidateIndex`, cached seed state), not the generic
  `ws4 watch` path. This process is encoded in
  `scripts/run_scenario_solve.py`, the FreshForge scenario-solve workflow in
  `workflows/freshforge/scenario_solve/`, and the `scenario_solve` stage of the
  model-build recipes.
- Follow the TSA's machine-readable model contract in
  `workflows/freshforge/model_contracts/<slug>.yaml` (documented in
  `docs/MODEL_CONTRACTS.md`). There is no generic lane-input curve fallback;
  TSA 03's canonical 35-AU OAF1-5%/genetic-worth workflow is
  `workflows/freshforge/contracts/tsa-03_35au_gw.yaml`.
- For the six formerly lane-generated TSAs (02, 04, 17, 22, 25, 30), the
  contract-declared rebuild is
  `workflows/freshforge/contracts/tsa-regeneration-rebuild.yaml`; it reads the
  published tables in `data/tsr_regeneration_assumptions/` and records residual
  caveats in each contract and `provenance/tsr_regeneration/crosswalk.json`.
- Start from the explicit seed schedule; never use `--seed-greedy` and call it a
  result.
- Targets: published level band, even-flow band, documented TSR stock floor.
- Read `report_targets.csv` / the state-watch summary; never call a seed
  infeasible.
- Check MAI: target MAI versus model MAI. If the model is short, return to steps
  1-3 before touching the optimizer.

## Known traps

- FAIB grid sums are not TSR landbase targets.
- A documented THLB can coexist with a calibrated spatial THLB.
- A correct THLB total can hide a wrong AU/SI assignment.
- A BTC run can be lower than TSR because it used the wrong SI field or species
  table, not because the forest is low-yield.
- A greedy seed collapsing is not a feasibility result.
- The 90% final-stock column is a diagnostic, not a binding TSR target.
- TSA 07 itself ends at 0.129 of initial stock.

## TSA 01 findings (2026-12-02)

### THLB

| Item | Value | Source |
|---|---:|---|
| CFMLB, 2017 base case | 501,246 ha | 2017 rationale p.13 |
| THLB, 2017 base case | 186,466 ha | 2017 rationale p.13 |
| CFMLB, 2016 discussion paper / official layer | 499,018 / 499,020.579 ha | 2016 DP p.9; official universe summary |
| current THLB, official layer | 156,509 / 156,509.52 ha | 2016 DP p.9; official universe summary |
| model THLB | 186,466 ha | calibrated from 156,509.52 by 1.1914 |

Aggregate THLB passes; the spatial THLB is calibrated, not a polygon-level
186,466 ha layer. The combined VRI universe also contains 263,342.9 ha THLB and
578,122.9 ha area; the extra 76,877 ha over the core universe is TFL/area-based
tenure and must not be used as the TSA THLB.

### Analysis units

- Model: 19 AUs with area; TSR: 33 AUs.
- Only 5 of 48 VRI strata matched the TSR stratum table.
- `au_id 103000` contains ESSF_BL / ESSF_PLI / ESSF_SE stands but is assigned TSR
  feature 23000 (ICH_FDI H). That is a wrong AU/curve assignment.
- VRI AU codes 103016 / 102016 / 101016 have 38,014 / 16,153 / 14,841 ha THLB but
  no direct TSR `au_table` row; they are folded into 103000 / 102000 / 101000.
- Gate: **fail**.

### Yield curves

Area-weighted at age 100:

| Comparison | Ratio |
|---|---:|
| BTC / TSR merchantable volume | 0.375 |
| BTC / original TIPSY merchantable volume | 0.375 |
| original TIPSY / TSR merchantable volume | 1.000 |
| BTC / TSR gross volume | 0.438 |

Example, feature 21000:

| Age 100 | TSR | original TIPSY | BTC |
|---|---:|---:|---:|
| merchantable volume, m3/ha | 436.4 | 436.4 | 87.6 |
| gross volume, m3/ha | 485.5 | 485.5 | 130.7 |
| height, m | 36.3 | 36.3 | 23.1 |

The original TIPSY output matches TSR exactly. The BTC output is at 37.5% of it,
and the height is low too, so this is a growth/SI problem, not a merchantable
volume definition. The leading suspect is that the BTC run used a different
SI/species curve than the `fd_si` value in `03_input-tsa01.csv`; check whether it
read `at_si=0` instead of `fd_si=15.7`. Gate: **fail**.

### Consequence

The observed ~300,000 m3/y on 186,466 ha THLB = 1.6 m3/ha/y is 58% of the
2.75 m3/ha/y TSR MAI, not 37.5%, because the schedule also draws on existing
stock. The 0.375 BTC/TSR curve ratio is still the dominant cause. The scenario
is not the cause. Do not tune the optimizer or call the TSA infeasible until the
BTC curves and AU assignment are fixed.

### Next actions

1. Rebuild the BTC input using the TSR SI species column (`fd_si`, not `at_si`),
   same species table, density, OAF1/OAF2.
2. Re-compare BTC / TSR at ages 50/100/150 and require ratio >= 0.90 and matching
   height.
3. Rebuild the AU mapping by `stratum` + `si_level`; verify every large VRI
   stratum lands on the correct TSR AU.
4. Re-run the state-watch scenario on the corrected model.
