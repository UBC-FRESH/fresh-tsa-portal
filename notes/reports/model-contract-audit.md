# Model contract audit

Date: 2026-12-27

Every TSA now has a machine-readable model contract in
`workflows/freshforge/model_contracts/<slug>.yaml`, checked by
`scripts/check_model_contracts.py` (dashboard gate `contracts`). The audit
checked all 35 non-screening instances against the contract's canonical dataset,
run, summary, targets, profile total, block count, analysis units, curve source
path and content fingerprint. **The contracts gate passes all 35.**

## TSA 03 correction and restoration

The documented TSA 03 model is the **35-AU** model on the official
45,627-block / 283,510 ha THLB universe with **Table 26 managed curves, OAF1
0.95 (5%), OAF2 0.95, Table 27 net genetic worth (Pli 7%, Sx 8%)** and the TSR
2011 base-case profile 802,470 / 752,400 / 881,290 m3/yr (162,580,800 m3).
The documented result is 162,617,002 m3, feasible, min period ratio 1.000015.

The P19 rebuild had overwritten this with the obsolete **21-AU / OAF1 ~0.61**
lane input (`fresh-tsa-portal/full-builds/tsa-03/data/03_input-tsa03.csv` and
`tipsy_params_tsa03.xlsx`), producing low managed curves (area-weighted CMAI
1.73 m3/ha/yr) and a `targets_short` solution. That shortcut is removed.
TSA 03 is restored to `ws4/build/compiled-35au-gw` and
`provenance/model_input_bundle_35au_gw`, with block centroids rebuilt from the
45627-block official model universe. Its canonical FreshForge workflow is
`workflows/freshforge/contracts/tsa-03_35au_gw.yaml`. The contract gate rejects
the 21-AU bundle and records OAF/genetic-worth rules explicitly.

## Six formerly flagged lane-generated sources (rebuilt P19.5)

The six instances that were previously marked `lane_generated_unverified`
(TSA 02, 04, 17, 22, 25 and 30) are now `canonical`. Their curves are rebuilt
from the published TSR regeneration tables and site-productivity layer by
`scripts/rebuild_tsr_regeneration_bundle.py`, with the extraction recorded by
`scripts/extract_tsr_regeneration_assumptions.py` in
`data/tsr_regeneration_assumptions/`. Each instance has a canonical bundle at
`provenance/model_input_bundle_tsr`, the input/output/crosswalk record under
`provenance/tsr_regeneration/`, and a `regeneration_rebuild` declaration in its
contract. The six builds are encoded in
`workflows/freshforge/contracts/tsa-regeneration-rebuild.yaml`.

| TSA | Published TSR source | Resulting source label | Known residual limitation |
|---|---|---|---|
| 02 | Table 21 SI/composition/delay/density; Table 22 GW; Section 7.3.4 OAFs | `tsr_regeneration_tsa02` | Armillaria moderate supplement in ICH Douglas-fir-leading stands is mentioned but not numerically published; standard OAF1 0.85 / OAF2 0.95 used. Rows with >5 species retain the top five renormalized (dropped species are logged); a few published composition rows sum 99/101/110 and are normalized. |
| 04 | Table 29 regeneration regimes; Table 8 SI classes; no GW | `tsr_regeneration_tsa04` | Table 29 duplicates unit 29 with delays 2 and 3; first (2) used. Natural Hw80/Bl20 uses first-line 4000 total split by composition. |
| 17 | Appendix A 61 silviculture analysis units (composition, stocking, delay, SI, GW, OAF) | `tsr_regeneration_tsa17` | Spatial spruce-weevil/Armillaria OAFs not tabulated per AU; Appendix A OAF1 0.85 / OAF2 0.95 used. |
| 22 | TSR 2022 rationale growth/OAF; 2017 DP Sections 8.2.3-8.6; provincial site-productivity raster | `tsr_regeneration_tsa22` | No per-AU RESULTS composition/density or SPAR GW in public package; AU leading species, 1200 stems/ha and GW 0 used. 2022 base case used standard OAF2 5%. |
| 25 | Table 19 grouped regeneration model; Sections 5.0/6.0; provincial site-productivity raster | `tsr_regeneration_tsa25` | Table 19 is grouped for reporting; individual RESULTS densities unavailable. Zero-area AU 2502001 uses TSR Table 17 HW average SI 22.6 and Table 19 21to25 density 931. |
| 30 | Table 17 regimes; Section 6.3.5 GW 2%; Section 6.3.1 method | `tsr_regeneration_tsa30` | Cedar rows differ only in delay and are selected by mean stand age; CWH_MB uses the Alder regime. |

These caveats are recorded in each contract's
`canonical.regeneration_rebuild.caveats` and are limitations of the public TSR
documents, not unverified lane substitutions. The old generic lane
`03_input-tsaXX.csv` / `tipsy_params_tsaXX.xlsx` files are no longer used.

After syncing the compiled-tsr curves, the six lanes were re-solved through the
FreshForge scenario-solve workflow. The first P19.5 pass exposed a sync defect:
`scripts/sync_compiled_curves.py` replaced the compiled curves but left each CC
treatment minimum harvest age derived from the previous curves (Patchworks sets
`begin = CMAI age - 20`), so TSA 02 could not harvest regenerated stands on the
correct schedule and showed a 56% minimum period ratio. The sync now refreshes
those curve-derived treatment ages as well (recorded per AU in the dataset
manifest), and all six lanes were re-solved after re-syncing the datasets. All
six now meet their active targets exactly: TSA 02 (145,482,584 / 145,440,000
m3), TSA 04 (33,148,102 / 33,120,000 m3), TSA 17 (68,551,095 / 68,350,000 m3;
over-performance free), TSA 22 (497,087,796 / 496,966,000 m3), TSA 25
(96,101,752 / 96,061,000 m3) and TSA 30 (252,101,181 / 252,000,000 m3), all with
objective 0.0 and exact replay. Overall 27/35 lanes meet every active target;
8 remain `targets_short` (TSA 10, 14, 15, 20, 27, 31, 38, 43) with recorded
dispositions.

## Other instances

- 33 `canonical`: curated provenance bundles/compiled datasets (27 previously
  canonical plus the six rebuilt above).
- 2 `documented_special_workflow`: TSA 01 (SI_c1=1.56 BTC bundle) and TSA 07
  (Golden Appendix C / compiled-reconstructed).

The full contract inventory (status, source label, bundle path and digest,
analysis units, blocks, THLB and profile total) is in
`data/tsr/model_contract_inventory.csv`.

## Enforcement added

- `scripts/model_contracts.py`: contract loader, source-path resolver and
  bundle/compiled-dataset SHA-256 fingerprint.
- `scripts/check_model_contracts.py`: contract gate; also runnable per TSA
  (`--slug tsa-03`).
- `scripts/extract_tsr_regeneration_assumptions.py` and
  `data/tsr_regeneration_assumptions/`: reproducible extraction of the six TSR
  regeneration sources plus the TSA 22/25 provincial site-productivity AU
  samples.
- `scripts/rebuild_tsr_regeneration_bundle.py`: contract-declared BatchTIPSY
  rebuild, validation, multi-method aggregation and canonical bundle install;
  refuses missing declarations.
- `scripts/build_known_curve_bundle.py`: contract is mandatory; source is the
  exact contract source, not a precedence fallback; lane-generated unverified
  sources are refused; canonical bundle mode copies the complete 35-AU TSA 03
  bundle; changed fingerprints fail.
- `scripts/build_full_batch.py`: generic lane-input BTC call removed; curve
  generation must use the contract-declared FreshForge workflow.
- `scripts/sync_compiled_curves.py`: can replace all planted curves when a
  contract bundle changed wholesale (`--allow-full-rewrite`), leaving natural
  curves untouched; it also refreshes the CC minimum harvest age
  (`CMAI age - 20`) derived from each rebuilt curve so the compiled model does
  not keep the previous curve's harvest schedule.
- Dashboard gate `contracts` added.
