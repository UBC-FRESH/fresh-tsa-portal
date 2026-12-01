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
TSA 08 Fort Nelson   dataset valid, official footprint 719,534 AFLB / 630,563 THLB, footprint base 278.6M / 278.5M target
```

The TSA 27 workflow is `workflows/freshforge/tsa27_model_build.yaml` and the
TSA 08 workflow is `workflows/freshforge/tsa08_model_build.yaml`.

TSA 08 is a working official-footprint model: 372,102 blocks, 719,534 ha AFLB,
630,563 ha THLB, 115.0M m3 initial managed stock. The footprint-scaled base
case (1.393M m3/yr) is feasible in 18 of 20 periods; periods 19-20 are 4.8k and
27k m3 below target. It is marked `review`, not validated, because the official
FAIB footprint covers only 44.0% of the published 1,432,269 ha THLB.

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

The other 15 packages do not publish an existing-managed AU area/yield table.
They publish TIPSY regeneration inputs instead (BEC, leading species, site
index, species composition, density). `scripts/extract_tsr_managed_inputs.py`
extracts the density-pair layout; it currently finds 108 rows for TSA 01. The
remaining layouts are TSA-specific vertical or wide-percentage tables. For these
TSAs the correct path is to generate the managed curves from the published
regeneration inputs with BTC, not to look for a 500-series table that is not
there.

`scripts/build_tsr_btc_input.py` converts the extracted Table 19/20 rows into
BTC input. TSA 01 is the first complete run: 51 existing-managed and 51
future-managed curves generated with the known-good BTC wrapper.

```text
TSA 01 existing  51 features  age100  75.2 - 536.7 m3/ha  age200 258.1 - 802.2
TSA 01 future    51 features  age100  75.2 - 522.8 m3/ha  age200 262.4 - 763.6
```

The summary is `data/tsa01_btc_generation_summary.json`.

`scripts/extract_tsr_managed_inputs_special.py` handles the two other
layouts found in the 15 regeneration-input packages:

```text
TSA 03 Bulkley    vertical BEC/species table   34 rows
TSA 11 Kamloops   wide BEC x species table     15 rows
```

The structured rows are in `data/tsr_managed_regeneration_inputs/`.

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

## TSA 01 and batch pilot (latest)

TSA 01 has 102 generated BTC curves integrated into
`data/tsa01_btc_bundle` (51 existing + 51 future; 3,672 points; 0 fallbacks).
The full VRI/VDYP build is running with the Xvfb display fix.

A first batch pilot is rebuilding TSA 02, 03, 05 and 09 from the public VRI
through FEMIC/VDYP/TIPSY-bridge/Patchworks/WS4. These pilot builds establish the
checkpoints and landbase for the later official-THLB and BTC-curve replacement.

## Rebuild queue (latest)

```text
feasible review models    TSA 01, 02, 03
validated                 TSA 07
footprint review          TSA 08
running batch 1           TSA 05, 09
running batch 2           TSA 04, 10, 11, 12
running batch 3           TSA 13, 14, 15, 16
running diagnostic        TSA 27 state-watch on the 500-series AU build
remaining after batches   TSA 17, 18, 20, 22, 23, 24, 25, 26, 29, 30,
                          31, 38, 39, 40, 41, 43, 44, 45, 48
```

## Full rebuild queue in flight

All 20 remaining full-rebuild TSAs are now running across five batches:

```text
batch 2   TSA 11, 12, 16, 22
batch 3   TSA 16 (13/14/15 already built)
batch 4   TSA 22 (17/18/20 already built)
batch 5   TSA 23, 24, 25, 26
batch 6   TSA 29, 30, 31, 38, 39, 40, 41, 43, 44, 45, 48
```

TSA 04 is validated; TSA 15 is a feasible review model. The gate is at 32
unvalidated.

## Official-overlay calibration results

The official FAIB overlay is the binding calibration test. Results so far:

```text
TSA 02   official overlay feasible   145.47M / 145.44M   validated
TSA 04   official overlay feasible    33.26M /  33.12M   validated
TSA 01   official overlay            93.5M  / 125.56M   review
TSA 03   official overlay           112.1M  / 163.05M   review
TSA 05   official overlay           158.9M  / 164.94M   review
TSA 09   official overlay            71.6M  /  89.43M   review
TSA 14   official overlay           131.9M  / 157.75M   review
TSA 15   official overlay            42.1M  /  97.74M   review
TSA 17   official overlay            44.4M  /  68.35M   review
```

The proxy-landbase builds that pass their AAC targets are not automatically
valid: the official THLB removes large areas, and most TSA base cases are not
sustainable on the official layer with the current yield curves. TSA 02 and 04
are the two cases where the official overlay preserves the base case.
