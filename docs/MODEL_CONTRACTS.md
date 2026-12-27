# Model contracts

Every TSA model is pinned by a machine-readable contract in
`workflows/freshforge/model_contracts/<slug>.yaml`. The contract is the single
source of truth for:

- the canonical dataset, run, summary, targets and profile;
- the curve source bundle or compiled dataset and its SHA-256 fingerprint;
- the analysis-unit count/IDs, block count, THLB area and profile total;
- documented TSA-specific rules (for example TSA 03: 35 AUs, Table 26 managed
  curves with OAF1 5% / OAF2 5%, Table 27 net genetic worth Pli 7% / Sx 8%,
  Table 28 regeneration assumptions, and the 802,470/752,400/881,290 profile);
- for the six TSAs whose curves were previously generic lane BTC runs, the
  `regeneration_rebuild` declaration naming the published TSR regeneration
  table, the contract-declared builder and the residual caveats.

## Enforcement

- `scripts/build_known_curve_bundle.py` loads the contract and refuses any
  missing contract, changed source fingerprint, lane analysis-unit mismatch, or
  `lane_generated_unverified` source. There is no generic curve fallback.
- `scripts/check_model_contracts.py` runs as the `contracts` dashboard gate and
  fails when an instance, dataset, run, profile, targets or curve source drifts
  from its contract, or when a source is marked `lane_generated_unverified`.
- `scripts/build_full_batch.py` no longer invokes generic lane-input BatchTIPSY;
  curve generation must use the contract-declared FreshForge workflow.
- `scripts/rebuild_tsr_regeneration_bundle.py` is the contract-declared builder
  for TSA 02, 04, 17, 22, 25 and 30. It reads the extracted published TSR
  regeneration assumptions in `data/tsr_regeneration_assumptions/`, builds the
  TIPSY `03_input` rows per model AU, runs BatchTIPSY, validates every curve,
  aggregates multi-method regimes by published percentages, preserves the VDYP
  natural curves and writes the canonical bundle under
  `tsa-instances-consistent/<slug>/provenance/model_input_bundle_tsr`. It
  refuses any contract without a `regeneration_rebuild` declaration.
- The extraction is reproducible with
  `python scripts/extract_tsr_regeneration_assumptions.py --siteprod`. The
  site-productivity sampling for TSA 22/25 reads the provincial site-productivity
  raster at the official model-universe centroids and records area-weighted SI
  per AU in `data/tsr_regeneration_assumptions/tsa-{22,25}_siteprod_au_si.csv`.
- The FreshForge workflow
  `workflows/freshforge/contracts/tsa-regeneration-rebuild.yaml` rebuilds all
  six bundles and checks the contracts. After rebuilding, the planted compiled
  curves are rewritten with `scripts/sync_compiled_curves.py --codes ... --allow-full-rewrite`
  (the natural curves are left untouched) and the full-builds lane
  `compiled-tsr` mirror is kept identical to the instance dataset before the
  scenario solve. The sync also refreshes every CC treatment's curve-derived
  minimum harvest age (`CMAI age - 20`, matching the FEMIC Patchworks export)
  and records the per-AU changes in the dataset manifest; syncing curves
  without the treatment ages leaves the compiled model harvesting on the old
  curve's schedule. The TSA 03 canonical workflow is
  `workflows/freshforge/contracts/tsa-03_35au_gw.yaml`; the obsolete 21-AU /
  OAF1 ~0.61 TSA 03 model is explicitly rejected.

## TSR regeneration contracts (TSA 02, 04, 17, 22, 25, 30)

| TSA | Published source used | Mapping rule | Residual caveat |
|---|---|---|---|
| 02 | Boundary data package Table 21 (pp. 34-35), Table 22 GW, Section 7.3.4 OAFs | BEC zone + leading-species group; nearest Table 21 SI to AU area-weighted VRI SI; top-5 composition (top five retained/renormalized >5 species, dropped logged); Table 22 proportionate GW (Fdi 2.3, Lw 20.4, Pli 6.4, Sx 10.1); OAF1 0.85/OAF2 0.95 | Moderate Armillaria supplement for ICH Douglas-fir-leading stands not numerically published; standard OAFs used. A few Table 21 composition rows print sums 99/101/110 and are normalized. |
| 04 | Cassiar data package Table 29 (p. 49), Table 8/26 classes | Coastal/transitional vs interior species group and Table 8 SI class from AU mean SI; Table 29 regime; multi-method rows run separately and area-weighted; OAF1 0.82/OAF2 0.95; no GW | Table 29 prints unit 29 twice with delay 2 and 3; first occurrence used. Natural Hw80/Bl20 uses first-line 4000 total split by composition. |
| 17 | Robson Valley data package Appendix A (pp. 48-49) | BEC zone + leading-species letter; L/M/H model SI levels map to Appendix A units sorted by SI; composition, stocking, delay, SI, GW and OAF from Appendix A | Spatial spruce-weevil and Armillaria OAFs not tabulated per AU; Appendix A OAF1 0.85/OAF2 0.95 used. |
| 22 | TSR 2022 rationale growth/OAF sections; 2017 DP Sections 8.2.3-8.6 | TIPSY 4.4/BatchTipsy, standard OAF1 0.85/OAF2 0.95, planted, 1-year delay, 1200 stems/ha, AU leading VRI species; SI from provincial site-productivity raster per AU | TSR does not publish per-AU RESULTS species composition, RESULTS density or SPAR GW; leading species, 1200 stems/ha and GW 0 used. Armillaria OAF2 10% was not in the 2022 base case. |
| 25 | Haida Gwaii data package Table 19 (p. 50), Sections 5.0/6.0 | Provincial site-productivity SI per AU; species = AU leading species; density from the Table 19 class containing the SI; planted, delay 0, OAF1 0.85/OAF2 0.95, no GW | Table 19 is a grouped reporting table; zero-area AU 2502001 uses TSR Table 17 HW average SI 22.6 and Table 19 21to25 density 931. |
| 30 | Fraser data package Table 17 (p. 18), Section 6.3.5 | Leading species + AU area-weighted VRI SI select the Table 17 regime; Cedar age band from mean stand age; 2% average GW for planted Fd/Cw/Sw; Alder Fd75/Dr25; natural Hemlock/Balsam Hw100 @ 1700 | Cedar age rows differ only in delay; CWH_MB uses the Alder regime because Table 17 has no separate broadleaf row. |

All six contracts, bundles and instances are checked by
`python scripts/check_model_contracts.py`. No contract remains
`lane_generated_unverified`.
