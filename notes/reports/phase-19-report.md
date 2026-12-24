# Phase 19 report

Phase identifier: P19
Parent issue: #47
Branch: `feature/p19-tsr-faithful-curves`

## What changed

- Deleted the legacy TIPSY bridge from `fresh-community-forests/scripts/` and
  replaced its two callers with the known-valid BatchTIPSY BTC runner.
- Added `scripts/build_known_curve_bundle.py` and the `known_curve_bundle` stage
  to the generated recipes. Every managed curve is installed from the TSA's
  model contract; missing AUs, changed source fingerprints and forbidden
  high curves fail the stage.
- Rebuilt all 35 instances with the clean bundles and recorded the actual
  `curve_source` in every `instance.json`.
- **Scenario solve.** Added `scripts/run_scenario_solve.py`, the FreshForge
  scenario-solve workflow (`workflows/freshforge/scenario_solve/` with a
  35-case matrix) and the `scenario_solve` stage in every model-build recipe.
  It runs the resident `ws4-public-demo` `state-watch` SA from the explicit
  seed schedule against the published targets, simulates/reports the solved
  schedule, and requires exact replay. It reports `targets_met` or
  `targets_short`, never "infeasible".
- **Model contracts (P19.4).** Added machine-readable contracts for all 35
  TSAs in `workflows/freshforge/model_contracts/`, checked by
  `scripts/check_model_contracts.py` (dashboard gate `contracts`). Contracts
  pin canonical dataset/run/targets/profile, curve source fingerprint, analysis
  units, land base and documented rules. `scripts/build_known_curve_bundle.py`
  requires a contract and has no generic lane fallback; the generic
  `scripts/run_btc_curves.py` shortcut and its caller were removed.
- **TSA 03 restored.** The documented canonical TSA 03 model is the 35-AU
  Table 2 model on the official 45,627-block / 283,510 ha THLB universe with
  Table 26 managed curves, OAF1 0.95 / OAF2 0.95 (5%/5%) and Table 27 net
  genetic worth (Pli 7%, Sx 8%), profile 802,470/752,400/881,290. The earlier
  P19 rebuild had substituted the obsolete 21-AU / OAF1 ~0.61 lane input; that
  result is withdrawn. TSA 03 is restored to `compiled-35au-gw`,
  `provenance/model_input_bundle_35au_gw`, and a canonical FreshForge workflow
  `workflows/freshforge/contracts/tsa-03_35au_gw.yaml`. Its state-watch solve
  met all 20 targets: 162,617,002 m3 vs 162,580,800 m3, objective 0.0, exact
  replay, min ratio 1.000015, MAI 2.868.
- TSA 15 targets were corrected to the published 2023 100-year profile and its
  valid rerun is recorded.

## Scenario-solve result on the canonical clean-curve models

All 35 lanes were run through the FreshForge scenario-solve workflow on their
contract datasets. All results replay exactly.

- **25/35 meet every active target exactly** (`objective: 0.0`).
- **10/35 are `targets_short` after the solver budget**:

| TSA | Objective | Iterations | Elapsed s | Targets met | Min period ratio | Levels below | Flow below | Exact |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| tsa-10 | 3.7753 | 658,582 | 1800 | 19/39 | 0.4600 | 20 | 0 | True |
| tsa-14 | 1.0696 | 653,696 | 1808 | 16/20 | 0.5298 | 4 | 0 | True |
| tsa-15 | 2.4619 | 100,000 | 259 | 10/20 | 0.7156 | 10 | 0 | True |
| tsa-20 | 0.4642 | 704,103 | 1808 | 17/20 | 0.6612 | 3 | 0 | True |
| tsa-22 | 4.7323 | 344,612 | 1801 | 0/20 | 0.3012 | 20 | 0 | True |
| tsa-25 | 3.3982 | 847,629 | 1806 | 11/20 | 0.3957 | 9 | 0 | True |
| tsa-27 | 2.0700 | 1,000,000 | 369 | 13/20 | 0.4217 | 7 | 0 | True |
| tsa-31 | 0.0228 | 1,000,000 | 1429 | 32/39 | 0.9920 | 7 | 0 | True |
| tsa-38 | 0.8528 | 723,091 | 1807 | 16/20 | 0.6386 | 4 | 0 | True |
| tsa-43 | 0.5226 | 1,000,000 | 632 | 16/20 | 0.7667 | 4 | 0 | True |

`targets_short` is a solver outcome, not a feasibility proof. TSA 31 is within
0.8% of the exact levels; the others need solver continuation or a TSR
target/AAC/landbase decision. No bridge curves were used.

## Other contract audit findings

- 27 contracts use canonical curated provenance bundles or compiled datasets.
- 2 are documented special workflows (TSA 01, TSA 07).
- TSA 03 is restored as above.
- **6 are flagged `lane_generated_unverified`** by the contracts gate: TSA 02,
  04, 17, 22, 25 and 30 were generated from fresh BTC runs on lane
  `03_input-XXXX.csv` / `tipsy_params_tsaXX.xlsx` (the same generic input path
  that was wrong for TSA 03). They must be verified or rebuilt from their TSR
  regeneration assumptions before being called validated curve provenance.

## Verification snapshots

- `scripts/check_model_contracts.py --slug tsa-03`: pass.
- `scripts/check_model_contracts.py` across all 35: 6 findings, all the
  `lane_generated_unverified` instances above (the gate intentionally fails).
- Provenance audit: `PROVENANCE GATE: 10 review instance(s) explicitly
  dispositioned; 25 validated`.
- Dataset gate (`scripts/check_bundle.py`): 37 instances, 0 errors.
- No compiled dataset carries a 3,488 m3/ha curve; the maximum managed curve in
  the set is 2,283 m3/ha at TSA 31.
- Full tests, ruff, recipe and machine-path checks pass.

## Release state

`bc-scale-v1.6` remains pinned to the previous dataset and was not republished
against this changed dataset. The release gate remains red pending the ten
`targets_short` dispositions, the six flagged lane-generated curve sources and
an approved release.
