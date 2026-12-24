# Model contract audit

Date: 2026-12-24

Every TSA now has a machine-readable model contract in
`workflows/freshforge/model_contracts/<slug>.yaml`, checked by
`scripts/check_model_contracts.py` (dashboard gate `contracts`). The audit
checked all 35 non-screening instances against the contract's canonical dataset,
run, summary, targets, profile total, block count, analysis units, curve source
path and content fingerprint.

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

## Other 34 instances

- 27 `canonical`: curve source is a curated provenance bundle or compiled
  special dataset; fingerprint and instance paths match the contract.
- 2 `documented_special_workflow`: TSA 01 (SI_c1=1.56 BTC bundle) and TSA 07
  (Golden Appendix C / compiled-reconstructed).
- **6 `lane_generated_unverified`**: TSA 02, 04, 17, 22, 25 and 30 were built
  from fresh BTC runs on lane `03_input-XXXX.csv` / `tipsy_params_tsaXX.xlsx`
  (the same generic input path that was wrong for TSA 03). Their contracts are
  flagged and the `contracts` gate fails until each one is verified or rebuilt
  from its TSR regeneration assumptions. They are not treated as validated
  curve provenance.

## Enforcement added

- `scripts/model_contracts.py`: contract loader, source-path resolver and
  bundle/compiled-dataset SHA-256 fingerprint.
- `scripts/check_model_contracts.py`: contract gate; also runnable per TSA
  (`--slug tsa-03`).
- `scripts/build_known_curve_bundle.py`: contract is mandatory; source is the
  exact contract source, not a precedence fallback; lane-generated unverified
  sources are refused; canonical bundle mode copies the complete 35-AU TSA 03
  bundle; changed fingerprints fail.
- `scripts/build_full_batch.py`: generic lane-input BTC call removed; curve
  generation must use the contract-declared FreshForge workflow.
- Dashboard gate `contracts` added.
