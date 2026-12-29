# Model contract audit

Date: 2026-12-28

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
objective 0.0 and exact replay. Overall 27/35 lanes met every active target; the remaining eight (TSA 10, 14,
15, 20, 27, 31, 38, 43) were subsequently rebuilt in P19.7 below.

## Remaining eight generic fallback lanes rebuilt P19.7

The other eight lanes still pointed at their pre-rebuild generic single-species
1200 stems/ha, 1-year-delay, raw-VRI-SI bundles. They now have canonical
`provenance/model_input_bundle_tsr` bundles built by
`scripts/rebuild_tsr_regeneration_bundle.py`, assumptions recorded by
`scripts/extract_remaining_tsr_regeneration_assumptions.py` under
`data/tsr_regeneration_assumptions/`, and contract `regeneration_rebuild`
declarations. All eight compiled datasets were synced with
`scripts/sync_compiled_curves.py --allow-full-rewrite`, mirrored to the lane
`compiled-tsr` dataset, seeded, and re-solved through the FreshForge
scenario-solve workflow. All eight now meet their active targets exactly.

| TSA | Published TSR source | Result | Main correction | Residual limitation |
|---|---|---|---|---|
| 10 | Updated March 2010 DP Table 23; p. 32-33 notes | `targets_met` 80,317,401 / 80,237,060 m3 | 4500 stems/ha Hw/Ba (capped to TIPSY max 4444), 2000 Cw/Sx, 1400 Pl, 800 Ac; planted good / natural medium-poor; +10 m CWH hemlock OGSI; low-site/cottonwood existing natural curves | 24 generic AUs crosswalked to updated regimes; OGSI stand-weighted across ages; 2009 draft reference superseded. |
| 14 | June 2018 DP Tables 21/22 and 4/5; §8.3-8.5 | `targets_met` 157,855,615 / 157,750,000 m3 | Table 22 weighted mixed regimes, densities 1066-1555, delay 2/7, OAF 15/5, GW spruce 20% / pine 9%, provincial SIBEC SI | S50P40B10 uses B3 density 1509; SBS_AT alder mapped to balsam/DF mixture (published excludes deciduous-leading). |
| 15 | January 2021 DP §§5.3.3, 5.15.1-5.15.2, 6.3.1; Table 42; 2023 rationale p. 10 | `targets_met` 31,135,902 / 31,135,900 m3 | Provincial biophysical PSL SI per AU/species band; Table 42 GW; Table 38 min harvest ages 60 pine / 80 non-pine | RESULTS composition/density unavailable; leading species, 1200 stems/ha, planted, 1-year delay documented defaults; unlisted species GW zero. |
| 20 | July 2013 DP Table 16 p. 23 and p. 24; 2015 rationale pp. 14, 21 | `targets_met` 373,346,765 / 373,225,000 m3 | Table 16 weighted mixtures, 1400 stems/ha, delay 2, OAF2 5%, OAF1 20% pine-bearing; GW pine 7.176% / spruce 17.23%; PSL SI; obsolete 2006 reference replaced | Table 16 SI column blank (unadjusted SIBEC used); SBS_AT mapped to Spruce-leading mixture. |
| 27 | November 2009 DP Table 32, Table 38, Table 40; 2011 rationale p. 10 | `targets_met` 42,388,005 / 42,388,000 m3 | Table 32 2000 stems/ha mixtures, delay 2, OAF 15/5, paired average SI, GW Fdi 8.9/Lw 28/Sx 13.2%, Table 40 managed minimum harvest ages | Existing managed 500/600 series collapsed; 21 AUs mapped by rank to 15 future regimes; ESSF Hm mapped to Hemlock. |
| 31 | September 2008 DP Table 17, Table 4, §6.3.5; 2011 rationale pp. 17, 31 | `targets_met` 113,615,002 / 113,520,000 m3 | Table 17 total stems/ha mixed regimes, published SIA-adjusted SI, delay 1/2; AU 3103007 UNK_SX remapped from balsam to Cw/Sx Good/Medium; flow-feasible seed ramp | Table 17 omits OAF and numeric GW; standard 0.85/0.95 and zero GW used; combined species labels split evenly. |
| 38 | September 2015 DP Tables 27/28, Table 5; 2018 rationale p. 11 | `targets_met` 79,100,009 / 79,100,000 m3 | Table 27 zone/species/rating planted mixtures, density 1000, delay 2, OAF2 10% East DF / 5% else, future effective GW Fd11/Cw9.5/Hw14/Yc10.08%, PSL SI; corrected planted regeneration method | Zone collapse (CDF East, CWH_YC Clayoquot, other CWH West); Tables 25/26 old/contemporary collapsed to Table 27; six-species rows keep top five. |
| 43 | June 2001 analysis report Table A-9 and p. 115; 2002 rationale p. 13; 2013 postponement | `targets_met` 95,822,800 / 95,689,660 m3 | Table A-9 managed rows 201/203/205/207: mixed Hw/Pl/Sx/Bl, initial density 1100/1000, delay 3, OAF 15/5, 2% pine GW, inventory SI | Species SiteTools conversions unavailable; AU-weighted inventory SI used; generic 18 AUs cover only pure hemlock/balsam strata; 2019 PSL/RESULTS proposal not adopted. |

For TSA 15 and 27, `scripts/sync_compiled_curves.py` uses the published minimum
harvest ages recorded in the crosswalk (Table 38 60/80 and Table 40 managed
ages) instead of the CMAI-20 rule, and records the policy on each treatment
update. A non-declining seed ramp of +50 m3/yr per decade was used only to
start TSA 31's strict NDY flow target from a flow-feasible schedule; the solver
and recorded targets remain the official published profile. All eight solves
replay exactly with objective 0.0. The full pytest suite, ruff, machine-path
check, workflow validator and contracts gate pass; the provenance ledger now
records **35 validated, 0 review** non-screening instances.

## Other instances

- 33 `canonical`: curated provenance bundles/compiled datasets (the six P19.5
  and eight P19.7 rebuilt lanes among them).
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
  `scripts/extract_remaining_tsr_regeneration_assumptions.py` with
  `data/tsr_regeneration_assumptions/`: reproducible extraction of all fourteen
  TSR regeneration sources plus the TSA 14/15/20/38 species-band and TSA 22/25
  single-band provincial site-productivity samples.
- `scripts/rebuild_tsr_regeneration_bundle.py`: contract-declared BatchTIPSY
  rebuild, validation, multi-method aggregation, untreated-curve reuse for
  low-site/cottonwood TSA 10 units, and canonical bundle install; refuses
  missing declarations.
- `scripts/build_known_curve_bundle.py`: contract is mandatory; source is the
  exact contract source, not a precedence fallback; lane-generated unverified
  sources are refused; canonical bundle mode copies the complete 35-AU TSA 03
  bundle; changed fingerprints fail.
- `scripts/build_full_batch.py`: generic lane-input BTC call removed; curve
  generation must use the contract-declared FreshForge workflow.
- `scripts/sync_compiled_curves.py`: can replace all planted curves when a
  contract bundle changed wholesale (`--allow-full-rewrite`), leaving natural
  curves untouched; it also refreshes the CC minimum harvest age from each
  rebuilt curve (`CMAI age - 20`) or from the published TSR minimum-age value
  recorded in the crosswalk (TSA 15/27), recording the policy per treatment.
- Dashboard gate `contracts` added.
