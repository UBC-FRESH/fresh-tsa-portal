# BC-scale TSA model status

This note records the current state of the corrected BC-scale rollout after the
TSA 07 workflow was encoded in FreshForge and applied across the catalog.

## Validated

```text
TSA 07 Golden    validated   67,528 blocks   432,677 ha AFLB   141,530 ha THLB
```

TSA 07 is the reference implementation:

- true BTC curves with TSR OAF1 0.85 / OAF2 0.95 and genetic gains;
- Golden TSR Appendix C existing-managed 500-series AUs;
- TSR Table 59 minimum operability ages;
- natural-origin stands on natural totals;
- real VRI age 1-29 THLB cohort restored;
- even-flow objective 0.0 and TSR ending-stock objective 0.0.

The workflow is `fresh-tsa-portal/workflows/freshforge/tsa07_model_build.yaml`.

## Natural-total repair

The pre-fix Patchworks export used the future managed total on natural-origin
tracks. `scripts/fix_ws4_natural_totals.py` repaired every compiled TSA dataset:

```text
datasets repaired   37
datasets valid      37
tracks repaired     780,532
```

This is a curve correction only. It does not by itself validate a TSA base case.

## Full-input pilots

```text
TSA 27 Revelstoke    dataset valid, 500-series AUs added, seed 31.2M / 42.4M target
TSA 08 Fort Nelson   dataset valid, partial FAIB footprint scaled to full THLB, seed 196M / 633M target
```

The TSA 27 workflow is `workflows/freshforge/tsa27_model_build.yaml`. Both
pilots show that the generic export/overlay/build chain works, but the TSA
base case also needs the TSA-specific existing-managed AU areas and age-class
calibration. The TSA 08 official FAIB footprint covers 630,563 ha of the
1,432,269 ha published THLB, so the overlay scaling is not a substitute for a
land-base reconstruction.

## TSR data packages

`scripts/acquire_tsr_data_packages.py` downloads the newest published
`data_package` per TSA from `femic/metadata/tsr/tsa_documents.json`, extracts
text, and records whether the package contains existing-managed and yield-table
language:

```text
downloaded / text-extracted   34
missing data package           3
existing-managed text found   19
needs table parser            15
```

The files are in `full-builds/tsa-XX/reference/` and the status is in
`data/tsr_data_package_status.json`.

`scripts/extract_tsr_existing_managed.py` extracts the common Table 6/33
layout (`501 201 label ...`). It currently finds:

```text
TSA 05 Cranbrook    14 existing-managed AUs
TSA 09 Invermere    14 existing-managed AUs
TSA 27 Revelstoke   15 existing-managed AUs
```

The structured definitions are in `data/tsr_existing_managed_aus/`.

## Readiness

```text
base_case_validated                          1   TSA 07
full_inputs_ready_needs_tsr_au_calibration    4   TSA 08, 27, 46, 47
natural_curve_fixed_needs_full_rebuild       32
```

The live table is `data/bc_scale_status.md`.

## Next action

1. Parse each TSA's existing-managed AU definition table (Table 6/33/41 style)
   and, where present, the 500-series yield table.
2. Generate the missing 500-series curves with BTC from the parsed species, SI,
   density, OAF, regeneration delay, and genetic-gain inputs.
3. Map the TSA's age<=60 planted cohort to the existing-managed AUs, transition
   to the future managed AUs after harvest, and rerun the base-case search.
4. For the 32 checkpoint-missing TSAs, run the full VRI/VDYP/BTC/Patchworks/WS4
   rebuild using the latest TSR data package as the default vintage.
