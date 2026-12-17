# TSA 07 corrected FEMIC/WS4 build

This note records the corrected TSA 07 build after replacing the TIPSY bridge
curves with true BTC output, applying the published OAFs and genetic gains, and
adding the Golden TSR existing-managed (500-series) analysis units.

TSA 07 is **still not promoted**. The curve and operability fixes below are
validated; the remaining blocker is the 2025 VRI age structure, which is
described at the end.

## Data sources

```text
land base       FAIB TSA 07 THLB layer (tsa07_thlb.gdb, tsa07_thlb)
AFLB / THLB     432,677 ha / 141,530 ha
inventory       2025 Crown vegetated VRI checkpoint (vri_vclr1p_checkpoint7)
yield curves    true BatchTIPSY (BTC) TSR runs, not the removed TIPSY bridge
TSR tables      Golden TSA TSR4 Data Package, Appendices B and C
TSR rationale   AAC Rationale for Golden TSA, June 2010
```

The earlier generic `04_output` curves are not used. The bogus 3,488 m³/ha Cw
curve came from the removed TIPSY bridge, not from BTC.

## Curve inputs

The BTC input now carries the documented TSR assumptions:

```text
OAF1                 0.85  (15% reduction)
OAF2                 0.95  ( 5% reduction)
planting density     2,000 sph
genetic gain         existing managed: Se 2.9%, Pl 0.3%, Lw 1.6%
                     future managed:   Se 20.8%, Pl 12.0%, Lw 20.0%, Fd 21.1%
```

The future managed curves for TSA 07 are:

```text
Cw  low / mid / high at age 100:   124 / 243 / 539 m³/ha
Cw  low / mid / high at age 200:   513 / 665 / 1022 m³/ha
```

These are consistent with the TSR Appendix B future managed range (Cw poorest
221, moderate 359, best 499 at age 100). They are not uniformly low; the
earlier diagnosis that "all curves are too low" was incomplete.

## Existing-managed 500-series AUs

The Golden TSA TSR defines 45,803 ha of THLB as existing managed stands. Those
stands start on the published Appendix C 500-series curves and move to future
managed curves after harvest. The generic FEMIC bundle only carries natural
(100-series) and future managed (200-series) AUs, so the rebuild adds seven
conifer existing-managed AUs:

| AU | Type | TSR AU | TSR area (ha) | Age 100 m³/ha |
|---:|---|---:|---:|---:|
| 715001 | Fd dry | 501 | 3,779 | 614 |
| 715002 | Fd wet | 502 | 2,477 | 686 |
| 715003 | Cw | 503 | 4,036 | 966 |
| 715004 | Hw | 504 | 1,376 | 816 |
| 715005 | B, S | 505 | 15,479 | 728 |
| 715006 | S mixed | 506 | 7,722 | 685 |
| 715007 | Pine | 507 | 7,228 | 617 |

The 2025 VRI age<=60 planted cohort is 45,814 ha, almost exactly the TSR's
45,803 ha. The rebuild reassigns that cohort to the new AUs by leading species
and moves each AU to its future managed AU after clearcut.

The seven new AUs cover 45,260 ha of the 45,814 ha planted cohort. The
remaining 554 ha is deciduous-leading and is left on its existing AU.

## Minimum operability ages

The generic Patchworks exporter sets the clearcut minimum age to the managed
curve's CMAI age minus 20 years. For low-site AUs this produced minimum ages of
180-230 years, far above the TSR Table 59 merchantability ages. The rebuild
sets the TSR values explicitly:

```text
Fd dry / Fd wet / Hw / B,S / S mixed   60 years
Cw                                     50 years
Pine                                   40 years
```

This opens the full operable age domain to the search. It was the second major
cause of the middle-third bottleneck: the heuristic could only harvest a
narrow band of old stands.

## Natural-origin yield bug

The FEMIC Patchworks exporter was using the *managed* total curve for the
`feature.Yield.managed.Total` account even on natural-origin stands. The
species curves on the same select were natural, so the total and the species
sums disagreed. The effect was to overstate the initial managed growing stock
and make the harvest sequence cut too few hectares of too-old timber.

The exporter now uses the untreated/natural total for natural origin and the
managed total for planted origin. A regression test is in
`femic/tests/test_fmg_patchworks.py::test_build_forestmodel_xml_tree_uses_natural_total_for_natural_origin`.

Initial managed growing stock:

```text
before natural-origin fix   36.87M m³
after natural-origin fix    28.82M m³
Golden TSR Table 4 start    26.50M m³
```

## Workflow

```text
scripts/prepare_tsa07_existing_managed.py
  add the seven 500-series AUs to the bundle
  reassign the age<=60 planted VRI cohort to them

femic export patchworks
  --bundle-dir data/model_input_bundle_em
  --checkpoint data/vri_vclr1p_checkpoint7_em.feather

scripts/fix_tsa07_existing_managed_xml.py
  set TSR Table 59 minimum ages
  add the existing-managed -> future-managed AU transition

scripts/apply_faib_thlb.py
  official FAIB TSA 07 THLB overlay

ws4 build
  -> ws4/build/compiled-faib-thlb-em
```

The whole sequence is wrapped by:

```text
scripts/rebuild_tsa07_existing_managed.sh
```

## Current results

The pre-young-cohort dataset (`compiled-faib-thlb-em`) is useful as a control:

```text
AFLB                    432,677 ha
THLB                    141,530 ha
WS4 blocks               62,983
initial managed stock     28.82M m³   (TSR 26.50M)
harvest volume/ha         ~400 m³/ha  (TSR 339)
mean first-harvest age    ~153 years  (TSR ~100 after decade 7)
```

It cannot meet periods 3 and 6 because the VRI age 1-29 cohort is missing.
The final dataset is the real young-cohort reconstruction
(`compiled-faib-thlb-em-young`), described below.

## Remaining blocker: 2025 age structure

The 2025 VRI age distribution does not match the Golden TSR Table 29
distribution. The published table is the 2009 THLB distribution:

| TSR 2009 age range | TSR THLB ha |
|---|---:|
| 0 | 5,552 |
| 1-20 | 13,287 |
| 21-40 | 39,911 |
| 41-60 | 4,615 |
| 61-80 | 10,767 |
| 80-100 | 17,914 |
| 101-120 | 10,082 |
| 121-140 | 8,409 |
| 141-250 | 17,894 |
| 251+ | 13,099 |

Our 2025 model distribution is:

| Model 2025 age range | THLB ha |
|---|---:|
| 0-20 | 0 |
| 21-40 | 19,656 |
| 41-60 | 28,290 |
| 61-80 | 6,550 |
| 80-100 | 20,843 |
| 101-120 | 14,239 |
| 121-140 | 8,377 |
| 141-250 | 25,871 |
| 251+ | 17,704 |

The VRI has no stands younger than 30 years and too much old forest. The TSR's
21-40 cohort (39,911 ha in 2009) is the cohort that carries the middle third of
the TSR forecast; after the 16-year calendar shift it is roughly the 37-56
class in 2025. The VRI has only ~28,000 ha there and compensates with excess
area in the 80-100 and 141+ classes. The 2009-2025 regeneration area (about
24,000 ha at the base-case rate) is also absent from the VRI.

The FAIB overlay summary shows the same gap directly:

```text
official THLB                 141,530 ha
raw VRI coverage of THLB      107,941 ha
THLB with no VRI geometry      33,589 ha  (23.7%)
```

The overlay scales the covered area by 1.311 to hit 141,530 ha. That preserves
the total but inflates the existing stands instead of adding the missing
young/regenerating area. The missing 33,589 ha is the 0-20 cohort and part of
the 21-40 cohort in the TSR table.

### Diagnostic: level-only search

Removing the even-flow band and asking only for the 5.13M level shows where the
age gap binds:

```text
period  1      2      3      4      5      6      7-20
Mm³     5.13   5.13   1.81   5.06   5.12   3.35   5.13 (all)
```

Periods 3 and 6 are the gaps. Both correspond to age classes that are
under-represented in the VRI: the 2025 age 20-29 cohort (period 3, stands that
reach 50-60 years in 2045-2054) and the 2009-2025 regeneration cohort
(period 6, stands that reach 50-60 years in 2075-2084). Every other period can
meet 5.13M. This is a timing gap, not a long-run yield gap.

### Diagnostic: TSR ending stock

A second run adds the Golden TSR Table 4 decade-20 stock target
(17.27M m³ at our year 184-189) to the 20 level targets:

```text
run                    ws4/runs/base_case_stock_tsr20
period 19 stock        17.3M m³  (target met)
period harvest         4.3-4.75M m³/yr
```

The stock target is binding. Enforcing the TSR ending inventory at the 2025
VRI age structure costs about 0.4-0.8M m³/yr of harvest. That is the
quantified trade-off between the flat 5.13M flow and the TSR stock floor.

### Diagnostic: add the missing young cohort

A synthetic diagnostic adds 20,000 ha of young existing-managed stands
(10,000 ha at age 10 and 10,000 ha at age 0, distributed across the seven
500-series AUs by TSR area). This is **not** a provenance-valid dataset; it
tests whether the period 3 and 6 gaps are caused by the missing young cohort.

```text
dataset   ws4/build/compiled-faib-thlb-em-synthyoung-v2
targets   targets/base_case_level_only.yaml
run       ws4/runs/base_case_level_synthyoung_v2

objective          0.0
penalty            0.0
periods 1-20       5.13M m³/yr or better
```

The level-only search now meets every period. Period 6 rises from 3.35M to
5.14M, and all later periods remain at 5.13M. This confirms that the entire
remaining gap is the missing 2025 young cohort, not the yield curves or the
operability rules.

A diagnostic age calibration to the TSR Table 29 distribution was built
(`scripts/calibrate_tsa07_age_structure.py`, dataset
`compiled-faib-thlb-em-agecal`). It confirms that moving area into the missing
37-56 class changes the middle-third behaviour, but the calendar alignment
between the 2009 TSR and the 2025 VRI has to be resolved before that
calibration can be treated as provenance-valid. It is not promoted.

### Real reconstruction: the missing age 1-29 cohort

The missing young cohort was not actually absent from the VRI. It was dropped
by the legacy checkpoint filter in `femic/src/femic/pipeline/vri.py`:

```text
normalize_and_filter_checkpoint2_records
  PROJ_AGE_1 >= 30
  BASAL_AREA >= 5
  LIVE_STAND_VOLUME_125 >= 1
```

The FAIB overlay then scaled the remaining 107,941 ha of VRI-covered THLB by
1.311 to reach 141,530 ha. That is why the prepared checkpoint had no stands
younger than 30.

`scripts/reconstruct_tsa07_young_thlb.py` reads the full 2025 VRI, keeps the
productive conifer stands aged 1-29 inside the official FAIB THLB, assigns
them to the seven existing-managed AUs by leading species, and appends them
to the checkpoint:

```text
VRI age 1-29 polygons added   2,454
THLB area added              23,529 ha
age 1-5                       2,223 ha
age 6-10                      3,915 ha
age 11-15                     3,398 ha
age 16-20                     4,949 ha
age 21-25                     4,557 ha
age 26-29                     4,488 ha
```

The FAIB THLB scaling factor falls from 1.311 to 1.082, and the residual
THLB area with no VRI geometry falls from 33,589 ha to about 10,715 ha (7.6%).

The reconstructed dataset is:

```text
dataset   ws4/build/compiled-faib-thlb-em-young
blocks    67,528
AFLB      432,677 ha
THLB      141,530 ha
initial managed stock       23.20M m³
initial merchantable >=60   19.73M m³
```

The 2025 THLB age distribution is now:

| Age range | THLB ha |
|---|---:|
| 0-20 | 15,925 |
| 21-40 | 26,312 |
| 41-60 | 23,294 |
| 61-80 | 5,390 |
| 80-100 | 17,039 |
| 101-120 | 11,616 |
| 121-140 | 6,804 |
| 141-250 | 20,860 |
| 251+ | 14,290 |

Results on the real reconstructed data:

```text
greedy seed schedule     all 20 periods at 5.13M m³/yr, feasible
even-flow state-watch    objective 0.0, penalty 0.0, all periods at 5.13M
TSR ending-stock target  objective 0.0, period 19 stock 27.0M > 17.27M floor
```

The TSR ending-stock run is the strongest check: it meets both the flat
5.13M m³/yr harvest and the Golden TSR Table 4 decade-20 stock floor.

## Decision

The curve, OAF/genetic-gain, existing-managed, minimum-age, natural-yield and
young-cohort fixes are now validated on the 2025 VRI. The model reproduces the
Golden TSA 5.13M m³/yr base case with the TSR ending-stock floor.

TSA 07 can move from `blocked_unprovenanced_curves` to provenance review. The
remaining 10,715 ha of official THLB with no VRI geometry is a documented 7.6%
calibration gap, not a curve or operability defect. Before promotion, update
the provenance ledger with the young-cohort reconstruction and rerun
`make check-provenance`.
