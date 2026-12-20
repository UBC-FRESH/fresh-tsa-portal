# Phase 19 report

Phase identifier: P19
Parent issue: #47
Branch: `feature/p19-tsr-faithful-curves`

## What changed

- Deleted the legacy TIPSY bridge from `fresh-community-forests/scripts/` and
  replaced its two callers with the known-valid BatchTIPSY BTC runner.
- Added `scripts/run_btc_curves.py` for the upstream FEMIC/VDYP path: it
  prepares the raw TIPSY input with `fresh_tipsy.btc`, runs BatchTIPSY through
  `femic.pipeline.tipsy.run_btc_cli`, validates the output and writes the
  FEMIC `04_output` table.
- Added `scripts/build_known_curve_bundle.py` and the `known_curve_bundle` stage
  to the generated recipes. The stage replaces generic managed curves with
  known-valid TSR/BTC curves from the provenance bundle, validates every
  analysis unit is covered, refuses the forbidden 3,488 m3/ha value, and records
  the actual source in `model_input_bundle_tsr.summary.json`; the import writes
  that source into `instance.json` `curve_source`.
- Regenerated 35 recipes with the new stage and pointed Patchworks at
  `data/model_input_bundle_tsr` (TSA 07 uses the clean base bundle and adds the
  Golden Appendix C existing-managed AUs).
- Rebuilt all 35 instances, re-exported the forestmodel XML, recompiled the
  compiled-tsr datasets and imported the known-valid curve provenance.
- **Scenario solve, not a seed result.** Added `scripts/run_scenario_solve.py`
  and the FreshForge scenario-solve workflow
  (`workflows/freshforge/scenario_solve/workflow.yaml` plus `matrix.yaml` for
  all 35 lanes), and added the `scenario_solve` stage to the generated
  model-build recipes. The node rebuilds a stale candidate index from the clean
  dataset, runs the resident `ws4-public-demo` `state-watch` simulated annealer
  from the explicit seed schedule against the published targets, simulates the
  solved schedule, writes `report_targets.csv`, verifies `exact_match`, and
  writes the run summary. It reports `targets_met` or `targets_short`; it never
  calls a seed or a short solver result infeasible.
- Corrected TSA 15's stale `ws4/targets/base_case.yaml`: it still held the old
  2009 200-year 635,900 m3/yr profile (20 periods) while the published 2023
  profile is 100 years at 311,359 m3/yr (10 periods). Regenerated it from
  `base_case_profile.csv`; the first TSA 15 solve failed the exact-replay check
  because of that mismatch.

## Verification

- `grep -RIn tipsy_bridge scripts workflows tests` has no build-path call.
- 35/35 instances carry a truthful `curve_source` with a known-valid source:
  - 24 from `tsa-instances-consistent/.../provenance/model_input_bundle_tsr`
  - 2 from `.../model_input_bundle_btc`
  - 7 from fresh BatchTIPSY BTC (`lane_model_input_bundle_btc`)
  - TSA 01 from `tsa01_btc_bundle_si156`
  - TSA 07 from the validated `compiled-reconstructed` curves plus Appendix C
- 35/35 compiled datasets have no curve at or above 3,488 m3/ha; the maximum
  managed curve point in the set is 2,283 m3/ha.
- `scripts/check_workflow_recipes.py`: 35 recipes, 0 findings; FreshForge
  validates the scenario-solve matrix and the model-build recipes.
- Scenario-solve new unit tests pass (`tests/test_run_scenario_solve.py`).

## Scenario-solve result on the clean TSR/BTC curves

All 35 lanes ran through the FreshForge scenario-solve workflow using the clean
`compiled-tsr` dataset, the explicit seed schedule, a freshly fingerprinted
candidate index, and the published base-case targets. All results replay
exactly (`exact_match: true`) and meet the solver's `ws4-public-demo`
`state-watch` path.

- **24/35** meet every active target exactly (`objective: 0.0`).
- **11/35** are `targets_short` after the solver budget.

| TSA | Objective | Iterations | Elapsed s | Targets met | Min period ratio | Levels below | Flow below | Exact |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| tsa-03 | 5.5306 | 1,000,000 | 1398 | 1/20 | 0.2606 | 19 | 0 | True |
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

TSA 15's run in this table is the valid rerun against the corrected 100-year
targets (100,000 iterations); the initial 1M/1800s run used the stale target
file and failed the exact-replay guard, so it was not accepted.

## What this does and does not establish

- It establishes that **a real simulated-annealing attempt was run**: the
  previous P19 claim that ten instances were "infeasible" came only from
  simulating a greedy seed schedule and is retracted. The correct status is
  `targets_short` under the recorded solver budget.
- It does **not** prove those eleven targets are infeasible. TSA 31 is within
  0.8% of the exact levels (objective 0.0228); several others improved
  materially from the seed but remain short. Continuing the SA search from the
  solved schedules, or making a TSR target/AAC/landbase decision, is still
  required. No bridge fallback was used.
- Provenance audit after syncing the solved runs:
  `PROVENANCE GATE: 11 review instance(s) explicitly dispositioned; 24 validated`.

## Release state

`bc-scale-v1.6` remains pinned to the previous dataset and was not republished
against this ticket's changed dataset. The release gate remains red pending the
eleven `targets_short` dispositions and an approved release.

## Verification snapshots

- Dataset commit `6829c0ae` carries the synced state-watch base-case runs and
  provenance records (24 validated, 11 review dispositioned).
- Dataset gate (`scripts/check_bundle.py` in `tsa-instances-consistent`):
  `instances: 37 / errors: 0` at `6829c0ae`.
- No compiled dataset carries the 3,488 m3/ha curve; the maximum managed curve is
  2,283 m3/ha at TSA 31.
- Scenario-solve workflow: `workflows/freshforge/scenario_solve/workflow.yaml`,
  `workflows/freshforge/scenario_solve/matrix.yaml`;
  node script `scripts/run_scenario_solve.py`.
