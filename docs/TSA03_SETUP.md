# TSA 03 setup — Bulkley

Status: **10-year tactical plan complete at the current AAC**. The 2011 data
package and the January 2014 AAC rationale are local. The current AAC is
**833,268 m³/yr effective 2025-06-18** after the First Nation Woodlands
Licence (FNWL) N2M adjustment; the 2014 determination was 852,000 m³/yr. The
41% marginal sawlog/pulp partition is documented but deferred. The plan is a
volume/route screen, not a spatial harvest schedule.

## Basic facts

| Item | Value |
|---|---:|
| TSA | 03 — Bulkley |
| Region | North |
| Current AAC | **833,268 m³/yr** |
| 2014 determination | 852,000 m³/yr |
| FNWL N2M adjustment | −18,732 m³/yr |
| Effective date | 2025-06-18 |
| TSA AAC (2014) | 882,000 m³/yr (sawlog 520,000; M/P 362,000) |
| Community forest | 30,000 m³/yr |
| TSA area | 762,734 ha |
| AFLB | 500,034 ha |
| THLB | 283,510 ha |
| Model blocks | 89,346 |
| Base-case scheduled blocks | 33,586 |
| Base-case harvest target | 802,470 m³/yr |

The base-case 200-year profile (802,470 / 752,400 / 881,290 m³/yr) is the 2014
determination profile. It is not the current AAC; the current AAC is the
FNWL-adjusted 833,268 m³/yr.

## Adopted assumptions

| Item | Value |
|---|---|
| Mills | **BC-SAW-352** (Smithers), **BC-SAW-680** (Houston), **BC-SAW-384** (Burns Lake) |
| Live/dead | No live/dead partition; dead potential/MPB shelf life separate |
| AAC | **833,268 m³/yr** |
| M/P partition | 41% minimum, deferred |
| Horizon | **10-year first period**, 2026–2035 |
| Candidate pool | 10,000-block random sample of 30,913 scheduled blocks |
| Transport | three-mill route with one spur per block and component bridges |

Mill targets:

| Mill | Target (m³/yr) |
|---|---:|
| `BC-SAW-352` | 325,947 |
| `BC-SAW-680` | 437,801 |
| `BC-SAW-384` | 69,520 |
| **Total** | **833,268** |

## Constraint register

`docs/TSA03_CONSTRAINTS.md` and
`runtime/industrial/tsa03_setup/constraint_register.json` record the Bulkley
stack:

| Group | Count | Status |
|---|---:|---|
| Embedded THLB netdowns | 13 | **embedded** in the official THLB; do not reapply |
| Applied constraints | 5 | AAC, three mills, 10-year plan, native TSR ages, multi-mill route |
| Deferred spatial layers | 7 | M/P partition, VQO, seral/patch size, riparian/WTR, watersheds, wildlife, OGMA |
| Deferred aspatial constraints | 3 | NRL 8,100 m³/yr, dead potential/MPB shelf life, deciduous |
| Not modelled | 1 | community forest AAC |

The deferred layers are documented, not satisfied. The local dataset contains
the data package, model universe and THLB; the VQO/OGMA/riparian/UWR/WTR/
watershed/stand-quality layers are not local.

## Candidate pool and route

| Item | Value |
|---|---:|
| Candidate blocks | **10,000** |
| Candidate live volume | **14.15M m³** |
| Candidate area | **85,508 ha** |
| Component bridges | **392** |
| Bridge length | **140.4 km** (max 4.78 km) |
| Spur length | **5,962.2 km** |
| Road components | 395 |
| Mills | 3 |

The 392 component bridges are straight-line connectors costed as potential
road, not surveyed bridges. Route costs are indicative.

## 10-year FHOPS tactical plan

| KPI | Value |
|---|---:|
| Planning units | 10,000 |
| Options / transport arcs | 10,000 / 30,000 |
| Sawlog production | **8,332,680 m³** |
| Annual live | **833,268 m³/yr** |
| `BC-SAW-352` | 3,259,470 m³ total |
| `BC-SAW-680` | 4,378,010 m³ total |
| `BC-SAW-384` | 695,200 m³ total |
| Objective | **207,570,335 CAD** |
| Termination | **optimal** |
| Solve time | 5.8 s |
| Build time | 76.5 s |

Destination totals over 10 years match the mill targets exactly. Annual flows
range **791,605–874,931 m³** (95.0–105.0% of the current AAC) with a maximum
closing inventory of **41,663 m³**.

## Caveats

- **The AAC was reconciled.** The instance previously carried the 2014
  determination of 852,000 m³/yr with the 2025-06-18 effective date. The
  current AAC is 833,268 m³/yr after the FNWL N2M adjustment of −18,732 m³/yr.
- The 200-year base-case profile (802,470 / 752,400 / 881,290 m³/yr) is the
  2014 determination profile and is not the current AAC.
- The 10,000-block sample is a tactical screen, not the full 89,346-block
  model universe.
- The **41% marginal sawlog/pulp partition is not enforced** because no
  stand-quality attribute is available per block.
- The route graph has 395 components; the 392 component bridges are
  indicative.
- VQO, seral/patch size, riparian/WTR, watersheds, wildlife, and OGMA
  constraints are **deferred**, not satisfied.
- NRL (8,100 m³/yr), dead potential/MPB shelf life, and deciduous are not
  applied.
- The plan uses one sawlog product; species and grade mix are aggregated.

## Evidence

- `runtime/industrial/tsa03_setup/verification.json`
- `runtime/industrial/tsa03_setup/constraint_register.json`
- `data/tsr_reference/tsa-03/bulkley_tsa_aac_rationale.pdf`
- `data/tsr_reference/tsa-03/bulkley_2025_fnwl_adjustment.txt`
- `data/tsr_reference/tsa-03/03ts11dp.pdf`
- `scenarios/industrial/tsa03_tactical/route_summary.json`
- `tsa-instances-consistent/tsa-03/ws4/build/tsa03_tactical/summary.json`

## Next steps

1. Assign stand-quality classes and enforce the 41% M/P partition.
2. Fetch the deferred spatial payloads and apply the constraints.
3. Add NRL and dead-potential/MPB shelf life to a full NDY/strategic run.
4. Keep the 200-year base-case profile separate from the current
   FNWL-adjusted AAC.
