# TSA 39 setup — Sunshine Coast

Status: **10-year tactical plan complete** with the deciduous partition. The
plan is a volume/route screen, not a spatial harvest schedule.

## Basic facts

| Item | Value |
|---|---:|
| TSA | 39 — Sunshine Coast |
| Region | Coast |
| AAC | **1,050,000 m³/yr** |
| Effective date | 2024-06-06 |
| TSA area | 1,906,101 ha |
| AFLB | 425,863 ha |
| THLB | 222,894 ha |
| Model status | full |
| Model blocks | 45,311 |
| Base-case schedule | 20 × 10-year periods, **275,764,878 m³** |
| Base-case first-period rate | **1,363,000 m³/yr** |
| Base-case scheduled blocks | 10,447 |
| Base case vs AAC | 1.298× |

The base case starts at 1.363M m³/yr, above the 1.05M AAC. It is a
diagnostic, not an AAC-compliant plan.

## Adopted assumptions

| Item | Value |
|---|---|
| Mills | **Option A**: `BC-SAW-488` (Harmac) plus `BC-SAW-1467`, `BC-SAW-1710`, `BC-SAW-308`, `BC-SAW-935`, `BC-SAW-1728` |
| Live/dead | **No live/dead partition** in the 2010 DPKG |
| Deciduous partition | **85,900 m³/yr** proportional to 98,000/1,197,949 of the 2010 AAC |
| Conifer remainder | **964,100 m³/yr** |
| Horizon | **10-year first period**, 2026–2035 |
| AAC | 1,050,000 m³/yr |
| Candidate pool | all scheduled deciduous blocks + 3,000-block conifer sample |
| Transport | multi-mill route with one spur per block and component bridges |

Mill targets:

| Mill | Product | Target (m³/yr) |
|---|---|---:|
| `BC-SAW-488` | conifer | 922,303 |
| `BC-SAW-1467` | conifer | 25,250 |
| `BC-SAW-1710` | conifer | 5,652 |
| `BC-SAW-308` | conifer | 4,932 |
| `BC-SAW-935` | conifer | 4,316 |
| `BC-SAW-1728` | conifer | 1,647 |
| `DECIDUOUS_PARTITION` | deciduous | 85,900 |
| **Total** | | **1,050,000** |

## Constraint register

`docs/TSA39_CONSTRAINTS.md` and
`runtime/industrial/tsa39_setup/constraint_register.json` record the
Sunshine Coast stack:

| Group | Count | Status |
|---|---:|---|
| Embedded THLB netdowns | 12 | **embedded** in the official THLB; do not reapply |
| Applied constraints | 6 | AAC/live, deciduous partition, option A mills, 10-year plan, native TSR ages, multi-mill route |
| Deferred spatial layers | 9 | VQO, patch size/adjacency, community watershed/interface, old-seral/OGMA, WTR, riparian/ESA, wildlife/UWR, helicopter operability |
| Deferred aspatial constraints | 2 | NRL 12,650 m³/yr, partial-cutting retention |
| Not modelled | 1 | harvest profile priorities |

The deferred layers are documented, not satisfied. The local dataset contains
the model universe and THLB; the VQO/OGMA/riparian/watershed/interface/
wildlife/UWR/WTP/helicopter layers are not local.

## Candidate pool and route

| Item | Value |
|---|---:|
| Candidate blocks | **3,633** |
| Candidate live volume | **26.77M m³** |
| Candidate area | **69,146 ha** |
| Deciduous blocks / volume | **633 / 4.532M m³** |
| Conifer blocks / volume | **3,000 / 22.234M m³** |
| Component bridges | **792** |
| Bridge length | **389.3 km** (max 3.95 km) |
| Spur length | **2,654 km** |
| Road components | 795 |
| Mills | 6 real mills + deciduous partition |

The 792 component bridges are straight-line connectors costed as potential
road, not surveyed bridges. Route costs are indicative.

## 10-year FHOPS tactical plan

| KPI | Value |
|---|---:|
| Planning units | 3,633 |
| Options / transport arcs | 3,633 / 18,633 |
| Conifer | **9,641,000 m³** |
| Deciduous | **859,000 m³** |
| Total live | **10,500,000 m³** |
| Annual live | **1,050,000 m³/yr** |
| `BC-SAW-488` | 9,223,030 m³ total |
| `BC-SAW-1467` | 252,500 m³ total |
| `BC-SAW-1710` | 56,520 m³ total |
| `BC-SAW-308` | 49,320 m³ total |
| `BC-SAW-935` | 43,160 m³ total |
| `BC-SAW-1728` | 16,470 m³ total |
| `DECIDUOUS_PARTITION` | 859,000 m³ total |
| Objective | **311,068,066 CAD** |
| Termination | **optimal** |
| Solve time | 2.4 s |
| Build time | 16.9 s |

Destination totals over 10 years match the targets exactly. Annual total live
ranges **1,024,273–1,102,500 m³** (97.6–105.0% of AAC). Annual deciduous
volume ranges **69,939–101,861 m³** around the 85,900 m³/yr partition because
of block-size granularity; the 10-year total is exactly 859,000 m³.

## Caveats

- The 3,633-block pool is a tactical screen, not the full 45,311-block model
  universe.
- The route graph has 795 components; the 792 component bridges are
  indicative.
- VQO, patch size/adjacency, community watershed/interface, old-seral/OGMA,
  WTR, riparian/ESA, wildlife/UWR, and helicopter operability constraints are
  **deferred**, not satisfied.
- NRL (12,650 m³/yr) and partial-cutting retention are not applied.
- The deciduous partition is proportional to the 2010 DPKG; the current AAC
  rationale may specify a different absolute partition. The 2010 DPKG's
  95,000 m³/yr Weyerhaeuser deciduous NRFL is not separately identified; the
  deciduous product aggregates it.
- The 2010 DPKG has no live/dead partition.

## Evidence

- `runtime/industrial/tsa39_setup/verification.json`
- `runtime/industrial/tsa39_setup/constraint_register.json`
- `scenarios/industrial/tsa39_tactical/candidate_blocks.csv`
- `scenarios/industrial/tsa39_tactical/block_routes.csv`
- `scenarios/industrial/tsa39_tactical/route_summary.json`
- `scenarios/industrial/tsa39_tactical/scenario.yaml`
- `tsa-instances-consistent/tsa-39/ws4/build/tsa39_tactical/summary.json`
- `tsa-instances-consistent/tsa-39/ws4/build/tsa39_tactical/out/result.json`

## Next steps

1. Fetch the deferred spatial payloads and apply the constraints.
2. Add NRL and partial-cutting retention to a full NDY/strategic run.
3. Run the full 45,311-block universe or a larger candidate pool.
4. Start the next available TSA using the same runbook.
