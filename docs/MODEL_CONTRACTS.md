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
- for the fourteen TSAs whose curves were rebuilt from generic lane or
  pre-fix inputs, the `regeneration_rebuild` declaration naming the published
  TSR regeneration table, the contract-declared builder and the residual
  caveats.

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
  for TSA 02, 04, 10, 14, 15, 17, 20, 22, 25, 27, 30, 31, 38 and 43. It reads the extracted published TSR
  regeneration assumptions in `data/tsr_regeneration_assumptions/`, builds the
  TIPSY `03_input` rows per model AU, runs BatchTIPSY, validates every curve,
  aggregates multi-method regimes by published percentages, preserves the VDYP
  natural curves and writes the canonical bundle under
  `tsa-instances-consistent/<slug>/provenance/model_input_bundle_tsr`. It
  refuses any contract without a `regeneration_rebuild` declaration.
- The extraction is reproducible with
  `python scripts/extract_tsr_regeneration_assumptions.py --siteprod` for the
  six P19.5 lanes. The remaining eight sources are recorded by
  `python scripts/extract_remaining_tsr_regeneration_assumptions.py --siteprod`,
  which writes per-AU species-band provincial site-productivity samples for TSA
  14, 15, 20 and 38. The legacy TSA 22/25 single-band samples remain in
  `data/tsr_regeneration_assumptions/tsa-{22,25}_siteprod_au_si.csv`.
- The FreshForge workflow
  `workflows/freshforge/contracts/tsa-regeneration-rebuild.yaml` rebuilds all
  fourteen bundles and checks the contracts. After rebuilding, the planted compiled
  curves are rewritten with `scripts/sync_compiled_curves.py --codes ... --allow-full-rewrite`
  (the natural curves are left untouched) and the full-builds lane
  `compiled-tsr` mirror is kept identical to the instance dataset before the
  scenario solve. The sync also refreshes every CC treatment's curve-derived
  minimum harvest age (`CMAI age - 20`, matching the FEMIC Patchworks export)
  and records the per-AU changes in the dataset manifest; syncing curves
  without the treatment ages leaves the compiled model harvesting on the old
  curve's schedule. Where a published TSR table supplies minimum harvest ages
  (TSA 15 Table 38, TSA 27 Table 40), the crosswalk records the published ages
  and the sync uses them instead of the CMAI-derived age, with the policy
  recorded per treatment update. The TSA 03 canonical workflow is
  `workflows/freshforge/contracts/tsa-03_35au_gw.yaml`; the obsolete 21-AU /
  OAF1 ~0.61 TSA 03 model is explicitly rejected.

## TSR regeneration contracts (TSA 02, 04, 10, 14, 15, 17, 20, 22, 25, 27, 30, 31, 38, 43)

| TSA | Published source used | Mapping rule | Residual caveat |
|---|---|---|---|
| 02 | Boundary data package Table 21 (pp. 34-35), Table 22 GW, Section 7.3.4 OAFs | BEC zone + leading-species group; nearest Table 21 SI to AU area-weighted VRI SI; top-5 composition (top five retained/renormalized >5 species, dropped logged); Table 22 proportionate GW (Fdi 2.3, Lw 20.4, Pli 6.4, Sx 10.1); OAF1 0.85/OAF2 0.95 | Moderate Armillaria supplement for ICH Douglas-fir-leading stands not numerically published; standard OAFs used. A few Table 21 composition rows print sums 99/101/110 and are normalized. |
| 04 | Cassiar data package Table 29 (p. 49), Table 8/26 classes | Coastal/transitional vs interior species group and Table 8 SI class from AU mean SI; Table 29 regime; multi-method rows run separately and area-weighted; OAF1 0.82/OAF2 0.95; no GW | Table 29 prints unit 29 twice with delay 2 and 3; first occurrence used. Natural Hw80/Bl20 uses first-line 4000 total split by composition. |
| 17 | Robson Valley data package Appendix A (pp. 48-49) | BEC zone + leading-species letter; L/M/H model SI levels map to Appendix A units sorted by SI; composition, stocking, delay, SI, GW and OAF from Appendix A | Spatial spruce-weevil and Armillaria OAFs not tabulated per AU; Appendix A OAF1 0.85/OAF2 0.95 used. |
| 22 | TSR 2022 rationale growth/OAF sections; 2017 DP Sections 8.2.3-8.6 | TIPSY 4.4/BatchTipsy, standard OAF1 0.85/OAF2 0.95, planted, 1-year delay, 1200 stems/ha, AU leading VRI species; SI from provincial site-productivity raster per AU | TSR does not publish per-AU RESULTS species composition, RESULTS density or SPAR GW; leading species, 1200 stems/ha and GW 0 used. Armillaria OAF2 10% was not in the 2022 base case. |
| 25 | Haida Gwaii data package Table 19 (p. 50), Sections 5.0/6.0 | Provincial site-productivity SI per AU; species = AU leading species; density from the Table 19 class containing the SI; planted, delay 0, OAF1 0.85/OAF2 0.95, no GW | Table 19 is a grouped reporting table; zero-area AU 2502001 uses TSR Table 17 HW average SI 22.6 and Table 19 21to25 density 931. |
| 30 | Fraser data package Table 17 (p. 18), Section 6.3.5 | Leading species + AU area-weighted VRI SI select the Table 17 regime; Cedar age band from mean stand age; 2% average GW for planted Fd/Cw/Sw; Alder Fd75/Dr25; natural Hemlock/Balsam Hw100 @ 1700 | Cedar age rows differ only in delay; CWH_MB uses the Alder regime because Table 17 has no separate broadleaf row. |

| 10 | Kalum updated March 2010 DP Table 23 (pp. 29, 32-33); 2011 rationale p. 10 | Leading species group + site class from AU area-weighted inventory SI with +10 m CWH hemlock OGSI adjustment for stands >140 yr; Table 23 composition/density/delay/method/OAF; low-site and cottonwood AUs reuse the base untreated natural curve; TIPSY density capped at 4444 for published 4500 | Updated 2010 package supersedes the 2009 draft Table 19; 24 generic AUs are crosswalked to the updated regimes; OGSI is applied stand-weighted before AU averaging; cap 4500 -> 4444 stems/ha is recorded per AU. |
| 14 | Lakes June 2018 DP Tables 21/22 and Tables 4/5 (pp. 20-22, 52-53, 74-75) | Future managed stands are area-weighted mixtures of Table 22 regimes by leading-species group; planted spruce GW 20%, pine 9%, natural zero; OAF 15/5; delay 2 planted / 7 natural; provincial site-productivity SI per species band | Table 5 Spruce-leading S50P40B10(2%) uses Table 22 B3 (1509 stems/ha); Table 22 S2 delay printed 2s treated as 2 yr; SBS_AT AUs mapped to balsam/Douglas-fir mixture because deciduous-leading stands are excluded from the published managed AU definition. |
| 15 | Lillooet January 2021 DP §§5.3.3, 5.15.1-5.15.2, 6.3.1; Table 42; 2023 rationale p. 10 | Documented defaults: model AU leading VRI species, planted 1200 stems/ha, 1-year delay, OAF 0.85/0.95, Table 42 species GW, provincial biophysical site-productivity SI per AU/species band; Table 38 minimum harvest ages 60 pine / 80 non-pine | RESULTS composition and density are not in the public package; leading species, 1200 stems/ha, planted and 1-year delay are used as documented defaults; unlisted species GW zero. |
| 20 | Morice July 2013 DP Table 16 (p. 23) and p. 24 notes; 2015 rationale pp. 14, 21 | Area-weighted mixtures of Table 16 regimes within Balsam/Spruce/Pine leading groups (1400 stems/ha, planted, delay 2, OAF2 5%, OAF1 20% for pine-bearing mixtures); future GW pine 7.176% and spruce 17.23%; provincial site-productivity SI per species band | Full-builds reference pins the obsolete April 2006 DP; the rebuild uses the July 2013 DP in data/tsr_reference. Site-index column is blank in Table 16 and unadjusted SIBEC SI is used. SBS_AT alder AUs map to Spruce-leading mixture. |
| 27 | Revelstoke November 2009 DP Table 32 (p. 34), Table 38 (p. 38), Table 40 (pp. 33-34); 2011 rationale p. 10 | 200-series future managed regimes by leading-species group/site class: planted 2000 stems/ha, delay 2, OAF 15/5, mixed composition, paired average SI, Table 38 future net GW Fdi 8.9/Lw 28.0/Sx 13.2%; Table 40 managed minimum harvest ages averaged across paired age classes | Existing 500/600-series establishments are collapsed into the single treated curve; 21 generic species x SI AUs map by rank to 15 published future regimes; ESSF mountain hemlock maps to Hemlock and ESSF spruce/balsam to Balsam/Spruce. |
| 31 | Soo September 2008 DP Table 17 (p. 30), Table 4 (p. 18), §6.3.5 p. 31; 2011 rationale pp. 17, 31 | Eight published FD/Cw-Sx/Hw-Ba mixed regimes using total stems/ha and final composition, published average SI (including SIA-adjusted Fd/Hw), delay 1/2, standard OAF 0.85/0.95; AU 3103007 (UNK_SX) mapped to Cw/Sx Good/Medium | Table 17 does not publish OAFs or numeric GW (deferred to final analysis report); standard OAFs and zero GW used. Combined labels CW/YC, SX/HW, HM/HW split evenly. 33 generic AUs map to 8 regimes; UNK_SX curve mapping corrected without changing block/AU tables. |
| 38 | Arrowsmith September 2015 DP Tables 27/28 (pp. 39-43), Table 5 p. 19; 2018 rationale p. 11 | Table 27 future managed zone/leading/rating mixed regimes, planted, density 1000 (1600 red alder), delay 2, OAF1 15, OAF2 10% East Douglas-fir else 5%, future effective Table 28 GW (Fd 11%, Cw 9.5%, Hw 14%, Yc 10.08%), provincial site-productivity SI per species band | Model AUs lack East/West/Clayoquot TSB zones (CDF->East, CWH_YC->Clayoquot Cedar, other CWH->West); single treated curve uses Table 27 rather than Tables 25/26 old/contemporary; six-species rows keep top five with dropped minor species logged. |
| 43 | Nass 2001 analysis report Table A-9 (p. 114), §A.3.2.3 p. 115; 2002 rationale p. 13; 2013 postponement order | Table A-9 managed rows 201/203/205/207: planted 100%, 3-year delay, OAF 15/5, mixed Hw/Pl/Sx/Bl composition, published initial density (1100 hemlock / 1000 balsam), 2% pine GW, inventory-based SI | 2013 order kept the 2002 AAC/landbase in effect; the 2019 package's PSL/RESULTS proposal was not adopted. SiteTools species conversions are not in the public report, so AU area-weighted inventory SI is used; generic 18 AUs cover only pure hemlock and pure balsam strata. |

All fourteen contracts, bundles and instances are checked by
`python scripts/check_model_contracts.py`. No contract remains
`lane_generated_unverified`.
