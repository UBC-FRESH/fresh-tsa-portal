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
  compiled-tsr datasets, re-ran the base cases, geometry and import.

## Verification

- `grep -RIn tipsy_bridge scripts workflows tests` has no build-path call.
- 35/35 instances now have a truthful `curve_source` with a known-valid source:
  - 24 from `tsa-instances-consistent/.../provenance/model_input_bundle_tsr`
  - 2 from `.../model_input_bundle_btc`
  - 7 from fresh BatchTIPSY BTC (`lane_model_input_bundle_btc`)
  - TSA 01 from `tsa01_btc_bundle_si156`
  - TSA 07 from the validated `compiled-reconstructed` curves plus Appendix C
- 35/35 compiled datasets have no curve at or above 3,488 m3/ha; the maximum
  managed curve point in the set is 2,283 m3/ha.
- 35/35 provenance records report `true_batch_tipsy` with their actual known-valid
  source and max curve value.
- Provenance manifests updated: audit reports **25 validated** and **10 review
  dispositioned** (`infeasible_on_known_valid_curves`), not 35 validated.
- Feasibility on the published profiles with honest TSR/BTC curves: **25/35
  feasible**, **10 infeasible**:
  - TSA 03 min ratio 0.0960
  - TSA 10 0.3339
  - TSA 14 0.5298
  - TSA 15 0.1785
  - TSA 20 0.6612
  - TSA 22 0.3114
  - TSA 25 0.3957
  - TSA 27 0.4217
  - TSA 38 0.6386
  - TSA 43 0.7667
- TSA 48 is feasible at 1.000031 with its known-valid TSR bundle.
- TSA 07 is feasible at 1.000010 with the clean bundle plus Appendix C.

## Why the ten are short

The old feasible set depended on the bridge curves and/or old model universes.
On the current full-VRI stand universe the honest TSR/BTC curves leave genuine
mid-horizon profile gaps. Fixing them requires a TSR decision on target/AAC
levels or on the rebuilt landbase/age structure; no bridge fallback was used.

## Release state

`bc-scale-v1.6` remains pinned to the previous dataset commit and was not
republished against this ticket's changed dataset. The release gate will stay red
until the ten profile gaps are dispositioned and a new release is approved.

## Verification snapshots

- `python scripts/audit_instance_provenance.py --check` reports:
  `PROVENANCE GATE: 10 review instance(s) explicitly dispositioned; 25 validated`.
- Dataset gate (`scripts/check_bundle.py` in `tsa-instances-consistent`) reports
  `instances: 37 / errors: 0` at commit `5816b9b3`.
- No compiled dataset carries the 3,488 m3/ha curve; the maximum managed curve is
  2,283 m3/ha at TSA 31.
