# TSA 47 (GBR South): AAC/MAI-derived THLB

## Status

**Derived THLB reconstruction, not a published TSR value.**

TSA 47 (Great Bear Rainforest South) was created on January 1, 2017 from the
mainland portions of the former Kingcome (TSA 33) and Strathcona (TSA 37)
timber supply areas. No TSR data package or AAC rationale has been completed, so
the THLB is reverse engineered from the published AAC and the GBR Order
managed-forest MAI.

## Derivation

The 2016 GBR Order maintains:

- Managed forest: **550,032 ha**
- AAC cap: **2,500,000 m³/yr**

Implied managed-forest MAI:

```text
MAI = 2,500,000 / 550,032 = 4.545190098 m³/ha/yr
```

GBR South's published AAC is **830,500 m³/yr** (GBR Regulation s.10). The area
that just sustains that AAC at the implied MAI is:

```text
THLB = 830,500 / 4.545190098 = 182,720.6304 ha
```

## Reconstructed result

- GLB input: **1,991,790.14 ha** (reviewed TSA boundary)
- Analysis land base (existing compiled management land base): **692,823.735 ha**
- Derived THLB: **182,720.6304 ha**
- NTHLB: **510,103.1046 ha**
- Execution mode: `reconstructed`; 5 steps (2 applied, 3 no-op/reference)

## Rebuilt model universe and WS4

- 106,308 stands
- AFLB **692,823.74 ha**
- THLB **182,720.63 ha**
- NTHLB **510,103.10 ha**
- THLB share **26.37%**
- 26 AUs
- WS4 dataset valid; managed area **182,720.63 ha**
- Diagnostic even-flow schedule at 830,500 m³/yr; 100-year harvest **83,151,432.689 m³**
- Max sustainable yield **1,716,540.304 m³/yr**

## Caveat

This is an AAC/MAI-derived land base, not a completed TSR reconstruction. It is
the area that just sustains the published AAC at the GBR Order's implied
managed-forest MAI. The model universe uses the existing compiled GBR South
management land base with proportional retention. The QA row flags high managed
volume per hectare (1,639.3 m³/ha), reflecting coastal old-growth volumes.

## Sources

- 2016 Great Bear Rainforest Order: managed forest 550,032 ha; AAC cap 2,500,000 m³/yr.
- GBR (Forest Management) Regulation, s.10: GBR South AAC 830,500 m³/yr.
- `tsr/tsa-47/metadata/tsa47_thlb_netdown.recipe.yaml`
- `tsr/tsa-47/metadata/tsa47_thlb_reconstructed.audit.json`
- `tsa-47/provenance/model_universe_summary.json`
