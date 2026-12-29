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
- **P19.6 refresh curve-derived treatment ages after the six-lane curve sync.** The P19.5 solve left the compiled dataset CC minimum harvest ages derived from the previous curves (Patchworks sets `begin = CMAI age - 20`). `scripts/sync_compiled_curves.py` now recomputes those ages from each rebuilt treated curve and records the per-AU updates in the dataset manifest. After re-syncing the six lanes and regenerating their seed schedules and scenario solves, all six rebuilt lanes meet their active targets exactly (including TSA 02/22/25).
- **P19.7 rebuild the remaining eight lanes.** Added `scripts/extract_remaining_tsr_regeneration_assumptions.py`, per-TSA published tables/defaults and species-band provincial site-productivity samples, eight contract-declared builders, contract declarations/caveats, and worklist nodes. Rebuilt TSA 10, 14, 15, 20, 27, 31, 38 and 43 canonical bundles; synced compiled-tsr curves and treatments; corrected TSA 38 planted regeneration method and TSA 31 UNK_SX curve mapping; applied published TSA 15 Table 38 and TSA 27 Table 40 minimum harvest ages (recorded per treatment with policy); fixed TSA 15 spruce SX site-productivity fallback; rebuilt seed schedules and re-solved all eight. All eight now meet their active targets exactly.

## Scenario-solve result on the canonical clean-curve models

All 35 lanes were run through the FreshForge scenario-solve workflow on their contract datasets. All results replay exactly.

- **35/35 meet every active target exactly** (`objective: 0.0`).
- **0/35 are `targets_short`**; no shortfall dispositions remain.

`targets_short` is a solver outcome, not a feasibility proof; no bridge curves were used. See `notes/reports/phase-19-shortfall-dispositions.md` for the resolved history of the former eight shortfall lanes.

## Rebuilt TSR regeneration lanes (14)

| TSA | Published source | Solver status | Simulated / target m3 | Min ratio | Iterations | Elapsed s |
|---|---|---|---:|---:|---:|---:|
| tsa-02 | Boundary Table 21/22 | `targets_met` | 145,482,584 / 145,440,000 | 1.000012 | 1,000,000 | 576 |
| tsa-04 | Cassiar Table 29 | `targets_met` | 33,148,102 / 33,120,000 | 1.000021 | 1,000,000 | 938 |
| tsa-10 | Kalum updated 2010 Table 23 | `targets_met` | 80,317,401 / 80,237,060 | 1.000014 | 1,000,000 | 636 |
| tsa-14 | Lakes Tables 21/22 + Tables 4/5 | `targets_met` | 157,855,615 / 157,750,000 | 1.000012 | 1,000,000 | 806 |
| tsa-15 | Lillooet 2021 documented defaults + Table 38/42 | `targets_met` | 31,135,902 / 31,135,900 | 1.000000 | 100,000 | 55 |
| tsa-17 | Robson Valley Appendix A | `targets_met` | 68,551,095 / 68,350,000 | 1.000001 | 1,000,000 | 377 |
| tsa-20 | Morice 2013 Table 16 | `targets_met` | 373,346,765 / 373,225,000 | 1.000006 | 1,000,000 | 718 |
| tsa-22 | Okanagan TSR 2022 defaults + siteprod | `targets_met` | 497,087,796 / 496,966,000 | 1.000001 | 1,000,000 | 1205 |
| tsa-25 | Haida Gwaii Table 19 + siteprod | `targets_met` | 96,101,752 / 96,061,000 | 1.000007 | 1,000,000 | 699 |
| tsa-27 | Revelstoke Table 32/38/40 | `targets_met` | 42,388,005 / 42,388,000 | 1.000000 | 1,000,000 | 310 |
| tsa-30 | Fraser Table 17 | `targets_met` | 252,101,181 / 252,000,000 | 1.000002 | 1,000,000 | 786 |
| tsa-31 | Soo Table 17 + SIA | `targets_met` | 113,615,002 / 113,520,000 | 1.000000 | 100,000 | 48 |
| tsa-38 | Arrowsmith Table 27/28 | `targets_met` | 79,100,009 / 79,100,000 | 1.000000 | 100,000 | 59 |
| tsa-43 | Nass Table A-9 | `targets_met` | 95,822,800 / 95,689,660 | 1.000104 | 1,000,000 | 417 |

## Contract audit findings

- 35 validated and 0 explicitly dispositioned review instances (provenance ledger regenerated after the final sync).
- 33 canonical contracts and 2 documented special workflows (TSA 01, TSA 07); no `lane_generated_unverified` contract remains and the `contracts` gate passes all 35.
- Full contract inventory: `data/tsr/model_contract_inventory.csv`. Detailed fourteen-lane source/caveat audit: `notes/reports/model-contract-audit.md`. Resolved shortfall history: `notes/reports/phase-19-shortfall-dispositions.md`.

## Verification snapshots

- `python scripts/check_model_contracts.py`: 35 contracts checked, 0 findings.
- `python scripts/audit_instance_provenance.py --check`: 35 validated, 0 review dispositioned (2 screening-only).
- Full pytest suite, ruff, machine-path check, recipe/path checks and workflow validator pass.
- `python scripts/dashboard.py`: validator, tests, recipes, paths, contracts, provenance, release and verify gates all GREEN.

## Close-out (2026-12-29, maintainer-approved)

- Release `bc-scale-v1.7` is built against dataset `4300f2aa` with simulated stock
  metrics and 35 validated, 0 review, 2 screening-only, zero problems and 35/35
  feasible instance rows. The verifier reports no errors and no warnings.
- `scripts/dashboard.py`, `Makefile`, CI, `portal/app.py`, the release page and
  `scripts/build_portal_dashboard.py` now use `releases/bc-scale-v1.7`;
  `data/portal_dashboard.json` was regenerated from the v1.7 validated-instance
  table. The release gate is GREEN.
- Dataset-dependent contract/regeneration tests now skip cleanly when the
  sibling `tsa-instances-consistent` checkout is absent, so hosted CI passes on
  a portal-only checkout; the local dashboard still runs every test against the
  dataset.
- Phase 19 status is `complete` in `ROADMAP.md`; the dataset Phase 3 close-out
  is recorded at dataset commit `4300f2aa`.
