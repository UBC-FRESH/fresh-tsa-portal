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

## Decision

The candidate is **not promoted**. TSA 07 remains quarantined from the portal
and from base-case claims. The provenance gate still fails.

To unblock TSA 07:

1. Fix or replace the FEMIC/TIPSY managed curve source so H/M/L are distinct
   and the m³/ha values are plausible.
2. Apply the published TSA 07 AFLB/THLB land-base overlay to the VRI stands.
3. Rebuild the base-case seed and state-watch run against the corrected dataset.
4. Rerun `make check-provenance` and only then mount TSA 07 in the portal.
