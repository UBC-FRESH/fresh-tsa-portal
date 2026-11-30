# TSA 07 FEMIC rebuild candidate

This note records a full public-data FEMIC rebuild of TSA 07. The candidate
was **not promoted**. It fixed the stand geometry but did not pass the curve
and land-base provenance requirements.

## Workflow

```text
scripts/build_full_batch.py --only tsa-07 --force
```

This is the documented public pipeline:

```text
FEMIC instance init
→ GDAL VRI clip
→ FEMIC inventory / VDYP
→ TIPSY bridge
→ FEMIC post-TIPSY bundle
→ Patchworks export
→ WS4 build
```

No custom THLB-polygon runbook was used.

## Candidate geometry

```text
path:             fresh-tsa-portal/full-builds/tsa-07/ws4/build/compiled
blocks:           55,573 VRI stands
area:             548,800.0 ha
mean block:       9.875 ha
max block:        777.9 ha
blocks >1,000 ha: 0
```

This is the correct direction: the 3,775-ha and 19,127-ha “stands” from the
old THLB-polygon universe are gone. Geometry is now VRI stand scale.

## Candidate yield problem

The rebuilt curve bundle still has the same managed ICH_CW defect:

```text
managed ICH_CW_H   x100 = 2,124.06   x200 = 3,488.10
managed ICH_CW_M   x100 = 2,124.06   x200 = 3,488.10
managed ICH_CW_L   x100 = 2,124.06   x200 = 3,488.10
```

The H, M and L managed curves are identical. The build log shows why:

```text
21006: CW -> CW SI 9.0 (used 10.0) table tipsy45-db-cw-1040n00-tab
22006: CW -> CW SI 11.3 (used 11.3) table tipsy45-db-cw-1040n00-tab
23006: CW -> CW SI 17.1 (used 17.1) table tipsy45-db-cw-1040n00-tab
```

All three CW site classes use the same TIPSY table. The bridge selects a
table/run block by density, not by the site-index dimension inside the table.
This is upstream in `fresh-community-forests/scripts/tipsy_bridge.py` and
`fresh-tipsy`, not the portal.

The natural curves are not:

```text
unmanaged ICH_CW_H x200 = 608.7
unmanaged ICH_CW_M x200 = 405.3
unmanaged ICH_CW_L x200 = 304.8
```

The rebuilt managed standing volume is:

```text
standing volume:  362,475,653 m³
managed area:     548,800 ha
average:          660.5 m³/ha
```

That is still too high, and the managed curves still do not respond to site
class. The defect is therefore upstream in the public FEMIC/TIPSY curve
generation, not just in the old custom TSA 07 runbook.

## Candidate land-base mismatch

The candidate is an AFLB/VRI universe, not the published TSA 07 THLB universe:

```text
candidate AFLB:       548,800 ha
published TSA 07 AFLB: 432,677 ha
published TSA 07 THLB: 141,530 ha
```

The build did not apply the published TSA 07 THLB overlay. Promoting it would
replace one provenance error with another: correct VRI stand geometry but the
wrong land base and the wrong yield curves.



## FAIB THLB overlay

The official FAIB TSA 07 THLB layer was applied to the VRI stands:

```text
scripts/apply_faib_thlb.py
  --instance-root full-builds/tsa-07
  --thlb /srv/shared-data/gep/ws4/spatial-thlb/tsa07/tsa07_thlb.gdb
  --thlb-layer tsa07_thlb
  --target-aflb-ha 432677
  --target-thlb-ha 141530
```

Result:

```text
AFLB:          432,677 ha
THLB:          141,530 ha
NTHLB:         291,147 ha
THLB share:    32.7103%
WS4 blocks:    62,983
max block:     786.9 ha
mean block:    6.87 ha
blocks >1,000 ha: 0
```

The overlay is calibrated, not a pure polygon intersection:

```text
raw VRI coverage of official AFLB:  386,845.7 ha
raw VRI coverage of official THLB:  107,940.6 ha
AFLB scale:                          1.118474
THLB scale:                          1.311184
NTHLB scale:                         1.043893
```

The VRI stands cover only 76.3% of the official THLB area. The remaining
33,589 ha has no VRI stand geometry and is represented by scaling the covered
area to the published total. That is a documented calibration gap, not a
completed land-base reconstruction.

## Decision

The candidate is **not promoted**. TSA 07 remains quarantined from the portal
and from base-case claims. The provenance gate still fails.

To unblock TSA 07:

1. Fix or replace the FEMIC/TIPSY managed curve source so H/M/L are distinct
   and the m³/ha values are plausible.
2. Apply the published TSA 07 AFLB/THLB land-base overlay to the VRI stands.
3. Rebuild the base-case seed and state-watch run against the corrected dataset.
4. Rerun `make check-provenance` and only then mount TSA 07 in the portal.
