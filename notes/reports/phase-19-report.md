# Phase 19 report

Phase identifier: P19
Parent issue: #47
Branch: `feature/p19-tsr-faithful-curves`

## What changed

- Deleted the legacy TIPSY bridge from `fresh-community-forests/scripts/` and replaced its callers with contract-declared TSR/BTC curve workflows.
- Added `scripts/build_known_curve_bundle.py` and the `known_curve_bundle` stage to the generated recipes. Every managed curve is installed from the TSA contract; missing AUs, changed source fingerprints and forbidden high curves fail the stage.
- Rebuilt all 35 instances with clean bundles and recorded the actual `curve_source` in every `instance.json`.
- **Scenario solve.** Added `scripts/run_scenario_solve.py`, the FreshForge scenario-solve workflow (`workflows/freshforge/scenario_solve/` with a 35-case matrix), and the `scenario_solve` stage in every model-build recipe. It runs the resident `ws4-public-demo` `state-watch` SA from the explicit seed schedule against published targets, simulates/reports the solved schedule and requires exact replay. It reports `targets_met` or `targets_short`, never “infeasible”.
- **Model contracts (P19.4).** Added machine-readable contracts for all 35 TSAs in `workflows/freshforge/model_contracts/`, checked by `scripts/check_model_contracts.py` (dashboard gate `contracts`). Contracts pin canonical dataset/run/targets/profile, curve source fingerprint, analysis units, land base and documented rules. `scripts/build_known_curve_bundle.py` requires a contract and has no generic lane fallback; the generic `scripts/run_btc_curves.py` shortcut and its caller were removed.
- **TSA 03 restored.** The documented canonical TSA 03 model is the 35-AU Table 2 model on the official 45,627-block / 283,510 ha THLB universe with Table 26 managed curves, OAF1 0.95 / OAF2 0.95 (5%/5%) and Table 27 net genetic worth (Pli 7%, Sx 8%), profile 802,470/752,400/881,290. TSA 03 is restored to `compiled-35au-gw`, `provenance/model_input_bundle_35au_gw`, and the FreshForge workflow `workflows/freshforge/contracts/tsa-03_35au_gw.yaml`. Its state-watch solve met all 20 targets: 162,617,002 m3 vs 162,580,800 m3, objective 0.0, exact replay, min ratio 1.000015, MAI 2.868.
- **P19.5 regeneration rebuild.** Extracted the published TSR regeneration assumptions into `data/tsr_regeneration_assumptions/` (TSA 02 Table 21/22, TSA 04 Table 29, TSA 17 Appendix A, TSA 22 TSR 2022 rationale/2017 DP defaults + provincial site-productivity AU samples, TSA 25 Table 19 + provincial site-productivity AU samples, TSA 30 Table 17). Added `scripts/rebuild_tsr_regeneration_bundle.py`, `scripts/extract_tsr_regeneration_assumptions.py`, contract `regeneration_rebuild` declarations and the FreshForge workflow `workflows/freshforge/contracts/tsa-regeneration-rebuild.yaml`. Rebuilt canonical `provenance/model_input_bundle_tsr` bundles for the six formerly flagged TSAs, synced their compiled-tsr curves (leaving natural curves untouched), and cleared all `lane_generated_unverified` contract statuses. Residual public-document caveats are recorded in each contract and `notes/reports/model-contract-audit.md`.
- TSA 15 targets were corrected to the published 2023 100-year profile and its valid rerun is recorded.

## Scenario-solve result on the canonical clean-curve models

All 35 lanes were run through the FreshForge scenario-solve workflow on their contract datasets. All results replay exactly.

- **24/35 meet every active target exactly** (`objective: 0.0`).
- **11/35 are `targets_short` after the solver budget**:
  - **tsa-02** — objective 0.7623, 6/20 met, min ratio 0.5585, 1,000,000 iterations in 1126 s, exact replay True.
  - **tsa-10** — objective 3.7753, 19/39 met, min ratio 0.4600, 658,582 iterations in 1800 s, exact replay True.
  - **tsa-14** — objective 1.0696, 16/20 met, min ratio 0.5298, 653,696 iterations in 1808 s, exact replay True.
  - **tsa-15** — objective 2.4619, 10/20 met, min ratio 0.7156, 100,000 iterations in 259 s, exact replay True.
  - **tsa-20** — objective 0.4642, 17/20 met, min ratio 0.6612, 704,103 iterations in 1808 s, exact replay True.
  - **tsa-22** — objective 1.1394, 9/20 met, min ratio 0.5962, 423,401 iterations in 1801 s, exact replay True.
  - **tsa-25** — objective 0.1320, 11/20 met, min ratio 0.8686, 1,000,000 iterations in 1094 s, exact replay True.
  - **tsa-27** — objective 2.0700, 13/20 met, min ratio 0.4217, 1,000,000 iterations in 369 s, exact replay True.
  - **tsa-31** — objective 0.0228, 32/39 met, min ratio 0.9920, 1,000,000 iterations in 1429 s, exact replay True.
  - **tsa-38** — objective 0.8528, 16/20 met, min ratio 0.6386, 723,091 iterations in 1807 s, exact replay True.
  - **tsa-43** — objective 0.5226, 16/20 met, min ratio 0.7667, 1,000,000 iterations in 632 s, exact replay True.

| TSA | Objective | Iterations | Elapsed s | Targets met | Min period ratio | Levels below | Flow below | Exact |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| tsa-02 | 0.7623 | 1,000,000 | 1126 | 6/20 | 0.5585 | 14 | 0 | True |
| tsa-10 | 3.7753 | 658,582 | 1800 | 19/39 | 0.4600 | 20 | 0 | True |
| tsa-14 | 1.0696 | 653,696 | 1808 | 16/20 | 0.5298 | 4 | 0 | True |
| tsa-15 | 2.4619 | 100,000 | 259 | 10/20 | 0.7156 | 10 | 0 | True |
| tsa-20 | 0.4642 | 704,103 | 1808 | 17/20 | 0.6612 | 3 | 0 | True |
| tsa-22 | 1.1394 | 423,401 | 1801 | 9/20 | 0.5962 | 11 | 0 | True |
| tsa-25 | 0.1320 | 1,000,000 | 1094 | 11/20 | 0.8686 | 9 | 0 | True |
| tsa-27 | 2.0700 | 1,000,000 | 369 | 13/20 | 0.4217 | 7 | 0 | True |
| tsa-31 | 0.0228 | 1,000,000 | 1429 | 32/39 | 0.9920 | 7 | 0 | True |
| tsa-38 | 0.8528 | 723,091 | 1807 | 16/20 | 0.6386 | 4 | 0 | True |
| tsa-43 | 0.5226 | 1,000,000 | 632 | 16/20 | 0.7667 | 4 | 0 | True |

`targets_short` is a solver outcome, not a feasibility proof. Solver continuations from the solved schedules were run and are recorded in each manifest and `notes/reports/phase-19-shortfall-dispositions.md`; they did not prove the targets unreachable. The remaining lanes have recorded TSR target/AAC/landbase/curve or solver-continuation dispositions. No bridge curves were used.

## Rebuilt six TSR regeneration lanes

| TSA | Published source | Solver status | Simulated / target m3 | Min ratio | Iterations | Elapsed s |
|---|---|---|---:|---:|---:|---:|
| tsa-02 | Boundary Table 21/22 | `targets_short` | 139,306,721 / 145,440,000 | 0.558496 | 1,000,000 | 1126 |
| tsa-04 | Cassiar Table 29 | `targets_met` | 33,178,082 / 33,120,000 | 1.000016 | 1,000,000 | 937 |
| tsa-17 | Robson Valley Appendix A | `targets_met` | 84,973,101 / 68,350,000 | 1.000030 | 1,000,000 | 379 |
| tsa-22 | Okanagan TSR 2022 defaults + siteprod | `targets_short` | 466,307,079 / 496,966,000 | 0.596222 | 423,401 | 1801 |
| tsa-25 | Haida Gwaii Table 19 + siteprod | `targets_short` | 103,715,711 / 96,061,000 | 0.868607 | 1,000,000 | 1094 |
| tsa-30 | Fraser Table 17 | `targets_met` | 254,046,322 / 252,000,000 | 1.000000 | 1,000,000 | 695 |

## Contract audit findings

- 24 validated and 11 explicitly dispositioned review instances (provenance ledger regenerated after the final sync).
- 33 canonical contracts and 2 documented special workflows (TSA 01, TSA 07); no `lane_generated_unverified` contract remains and the `contracts` gate passes all 35.
- Full contract inventory: `data/tsr/model_contract_inventory.csv`. Detailed six-lane source/caveat audit: `notes/reports/model-contract-audit.md`. Shortfall decisions: `notes/reports/phase-19-shortfall-dispositions.md`.

## Verification snapshots

- `python scripts/check_model_contracts.py`: 35 contracts checked, 0 findings.
- Provenance audit: see final gate line in `docs/INSTANCE_PROVENANCE.md` (dashboard `provenance` gate GREEN).
- `python scripts/dashboard.py`: validator, tests, recipes, paths, contracts, provenance and verify gates GREEN; release gate RED until an approved release rebuild.
- Full pytest suite, ruff, recipe/path checks and workflow validation pass.

## Release state

`bc-scale-v1.6` remains pinned to the previous dataset and was not republished against this changed dataset. The release gate remains red pending the remaining `targets_short` dispositions and an approved release rebuild (likely `bc-scale-v1.7`). No maintainer approval for a release/tag has been requested or assumed.
