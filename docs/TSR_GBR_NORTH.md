# TSA 46 (GBR North): AAC/MAI-derived THLB

## Status

**Derived THLB reconstruction, not a published TSR value.**

TSA 46 (Great Bear Rainforest North) was created on January 1, 2017 from the
former North Coast (TSA 21) and Mid Coast (TSA 19) timber supply areas. No TSR
data package or AAC rationale has been completed, so the THLB is reverse
engineered from the published AAC and the GBR Order managed-forest MAI.

## Derivation

The 2016 GBR Order maintains:

- Managed forest: **550,032 ha**
- AAC cap: **2,500,000 m³/yr**

Implied managed-forest MAI:

```text
MAI = 2,500,000 / 550,032 = 4.545190098 m³/ha/yr
```

GBR North's published AAC is **803,000 m³/yr** (GBR Regulation s.5). The area
that just sustains that AAC at the implied MAI is:

```text
THLB = 803,000 / 4.545190098 = 176,670.2784 ha
```

## Reconstructed result

- GLB input: **8,699,672.52 ha** (reviewed TSA boundary)
- Analysis land base (existing compiled management land base): **2,376,233.638 ha**
- Derived THLB: **176,670.2784 ha**
- NTHLB: **2,199,563.36 ha**
- Execution mode: `reconstructed`; 5 steps (2 applied, 3 no-op/reference)

## Rebuilt model universe and WS4

- 223,223 stands
- AFLB **2,376,233.64 ha**
- THLB **176,670.28 ha**
- NTHLB **2,199,563.36 ha**
- THLB share **7.43%**
- 30 AUs
- WS4 dataset valid; managed area **176,670.28 ha**
- Diagnostic even-flow schedule at 803,000 m³/yr; 100-year harvest **80,375,443.593 m³**
- Max sustainable yield **1,629,275.507 m³/yr**

## Caveat

This is an AAC/MAI-derived land base, not a completed TSR reconstruction. It is
the area that just sustains the published AAC at the GBR Order's implied
managed-forest MAI. The model universe uses the existing compiled GBR North
management land base with proportional retention. The QA row flags high managed
volume per hectare (2,066.2 m³/ha), reflecting coastal old-growth volumes.

## Sources

- 2016 Great Bear Rainforest Order: managed forest 550,032 ha; AAC cap 2,500,000 m³/yr.
- GBR (Forest Management) Regulation, s.5: GBR North AAC 803,000 m³/yr.
- `tsr/tsa-46/metadata/tsa46_thlb_netdown.recipe.yaml`
- `tsr/tsa-46/metadata/tsa46_thlb_reconstructed.audit.json`
- `tsa-46/provenance/model_universe_summary.json`
