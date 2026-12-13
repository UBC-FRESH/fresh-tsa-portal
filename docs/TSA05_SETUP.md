# TSA 05 setup — Cranbrook

Status: **10-year tactical plan complete**. The 2016 data package was used; the
33,000 m³/yr marginal-stand partition is documented but deferred. The plan is a
volume/route screen, not a spatial harvest schedule.

## Basic facts

| Item | Value |
|---|---:|
| TSA | 05 — Cranbrook |
| Region | South |
| AAC | **808,000 m³/yr** (2017 determination) |
| 2009 TSA AAC | 898,210 m³/yr |
| Marginal-stand partition | 33,000 m³/yr |
| Effective date | 2017-08-24 |
| TSA area | 1,484,998 ha |
| AFLB | 782,344 ha |
| THLB | 351,765 ha |
| Model blocks | 124,098 |
| Base-case scheduled blocks | 49,525 |
| Base-case harvest target | 824,700 m³/yr |

## Adopted assumptions

| Item | Value |
|---|---|
| Mills | **BC-SAW-132** (Elko), **BC-SAW-1288** (Wynndel), **BC-SAW-456** (Cranbrook) |
| Live/dead | No live/dead partition; dead potential separate |
| AAC | **808,000 m³/yr** |
| Marginal partition | 33,000 m³/yr, deferred |
| Horizon | **10-year first period**, 2026–2035 |
| Candidate pool | 10,000-block random sample of 49,525 scheduled blocks |
| Transport | three-mill route with one spur per block and component bridges |

Mill targets:

| Mill | Target (m³/yr) |
|---|---:|
| `BC-SAW-132` | 554,447 |
| `BC-SAW-1288` | 229,243 |
| `BC-SAW-456` | 24,310 |
| **Total** | **808,000** |

## Constraint register

`docs/TSA05_CONSTRAINTS.md` and
`runtime/industrial/tsa05_setup/constraint_register.json` record the Cranbrook
stack:

| Group | Count | Status |
|---|---:|---|
| Embedded THLB netdowns | 13 | **embedded** in the official THLB; do not reapply |
| Applied constraints | 5 | AAC, three mills, 10-year plan, native TSR ages, multi-mill route |
| Deferred spatial layers | 6 | marginal partition, VQO, seral, patch size, watersheds/grizzly, riparian/WTR/OGMA |
| Deferred aspatial constraints | 3 | NRL 32,745 m³/yr, dead potential, deciduous |
| Not modelled | 0 | — |

The deferred layers are documented, not satisfied. The local dataset contains
the data package, model universe and THLB; the VQO/OGMA/riparian/UWR/WTR/
watershed/stand-quality layers are not local.

## Candidate pool and route

| Item | Value |
|---|---:|
| Candidate blocks | **10,000** |
| Candidate live volume | **9.07M m³** |
| Candidate area | **59,881 ha** |
| Component bridges | **696** |
| Bridge length | **125.6 km** (max 2.57 km) |
| Spur length | **3,882.8 km** |
| Road components | 699 |
| Mills | 3 |

The 696 component bridges are straight-line connectors costed as potential
road, not surveyed bridges. Route costs are indicative.

## 10-year FHOPS tactical plan

| KPI | Value |
|---|---:|
| Planning units | 10,000 |
| Options / transport arcs | 10,000 / 30,000 |
| Sawlog production | **8,080,000 m³** |
| Annual live | **808,000 m³/yr** |
| `BC-SAW-132` | 5,544,470 m³ total |
| `BC-SAW-1288` | 2,292,430 m³ total |
| `BC-SAW-456` | 243,100 m³ total |
| Objective | **216,872,570 CAD** |
| Termination | **optimal** |
| Solve time | 5.3 s |
| Build time | 69.0 s |

Destination totals over 10 years match the targets exactly. Annual total live
ranges **801,568–814,432 m³** (99.2–100.8% of AAC).

## Caveats

- The 10,000-block sample is a tactical screen, not the full 124,098-block
  model universe.
- The **33,000 m³/yr marginal-stand partition is not enforced** because no
  PFT/stand-quality attribute is available per block.
- The route graph has 699 components; the 696 component bridges are
  indicative.
- VQO, seral, patch size, watersheds/grizzly, and riparian/WTR/OGMA are
  **deferred**, not satisfied.
- NRL (32,745 m³/yr), dead potential, and deciduous are not applied.
- The plan uses one sawlog product; species and grade mix are aggregated.

## Evidence

- `runtime/industrial/tsa05_setup/verification.json`
- `runtime/industrial/tsa05_setup/constraint_register.json`
- `data/tsr_reference/tsa-05/05tsdp16_updated_May_2016.pdf`
- `scenarios/industrial/tsa05_tactical/route_summary.json`
- `tsa-instances-consistent/tsa-05/ws4/build/tsa05_tactical/summary.json`

## Next steps

1. Assign PFT/marginal-stand classes and enforce the 33,000 m³/yr partition.
2. Fetch the deferred spatial payloads and apply the constraints.
3. Add NRL and dead potential to a full NDY/strategic run.
4. Start the next available TSA using the same runbook.
