# TSA 38 setup — Arrowsmith

Status: **10-year tactical plan complete** with the deciduous NRFL partition.
The plan is a volume/route screen, not a spatial harvest schedule.

## Basic facts

| Item | Value |
|---|---:|
| TSA | 38 — Arrowsmith |
| Region | Coast |
| AAC | **272,911 m³/yr** |
| Effective date | 2025-01-31 |
| TSA area | 2,165,938 ha |
| AFLB | 114,940 ha |
| THLB | 54,444 ha |
| Model status | full |
| Model blocks | 178,778 |
| Base-case schedule | 20 × 10-year periods, **79,104,244 m³** |
| Base-case first-period rate | **392,000 m³/yr** |
| Base-case scheduled blocks | 61,565 |
| Base case vs AAC | 1.436× |

The base case starts at 392,000 m³/yr, above the 272,911 AAC. It is a
diagnostic, not an AAC-compliant plan.

## Adopted assumptions

| Item | Value |
|---|---|
| Mills | **Option A local**: `BC-SAW-1276`, `BC-SAW-1708`, `BC-SAW-1064` (conifer) + `BC-PAP-938` (deciduous/pulp) |
| Live/dead | **No live/dead partition** in the 2015 DPKG |
| Deciduous partition | **6,300 m³/yr** red-alder NRFL; conifer remainder **266,611 m³/yr** |
| Horizon | **10-year first period**, 2026–2035 |
| AAC | 272,911 m³/yr |
| Candidate pool | all scheduled DR-leading blocks + 12,000-block conifer sample |
| Transport | multi-mill route with one spur per block and component bridges |

Mill targets:

| Mill | Product | Target (m³/yr) |
|---|---|---:|
| `BC-SAW-1276` | conifer | 93,500 |
| `BC-SAW-1708` | conifer | 48,550 |
| `BC-SAW-1064` | conifer | 124,561 |
| `BC-PAP-938` | deciduous | 6,300 |
| **Total** | | **272,911** |

## Constraint register

`docs/TSA38_CONSTRAINTS.md` and
`runtime/industrial/tsa38_setup/constraint_register.json` record the
Arrowsmith stack:

| Group | Count | Status |
|---|---:|---|
| Embedded THLB netdowns | 12 | **embedded** in the official THLB; do not reapply |
| Applied constraints | 6 | AAC/live, deciduous NRFL, option A mills, 10-year plan, native TSR ages, multi-mill route |
| Deferred spatial layers | 10 | VQO, adjacency, community interface, watershed, spotted owl/murrelet, UWR, OGMA/old-seral, WTR, riparian/ESA, Clayoquot/east-west/Gulf Islands |
| Deferred aspatial constraints | 3 | NRL 8,038 m³/yr, variable retention (-18%/-40%), root-disease adjustment |
| Not modelled | 1 | east/west harvest reporting split |

The deferred layers are documented, not satisfied. The local dataset contains
the model universe and THLB; the VQO/OGMA/riparian/watershed/interface/
spotted-owl/UWR/WTR/Clayoquot layers are not local.

## Candidate pool and route

| Item | Value |
|---|---:|
| Candidate blocks | **13,948** |
| Candidate live volume | **5.127M m³** |
| Candidate area | **10,929 ha** |
| Deciduous blocks / volume | **1,948 / 0.733M m³** |
| Conifer blocks / volume | **12,000 / 4.395M m³** |
| Component bridges | **1,298** |
| Bridge length | **276.6 km** (max 4.31 km) |
| Spur length | **4,296 km** |
| Road components | 1,301 |
| Mills | 4 |

The 1,298 component bridges are straight-line connectors costed as potential
road, not surveyed bridges. Route costs are indicative.

## 10-year FHOPS tactical plan

| KPI | Value |
|---|---:|
| Planning units | 13,948 |
| Options / transport arcs | 13,948 / 37,948 |
| Conifer | **2,666,110 m³** |
| Deciduous | **63,000 m³** |
| Total live | **2,729,110 m³** |
| Annual live | **272,911 m³/yr** |
| `BC-SAW-1276` | 935,000 m³ total |
| `BC-SAW-1708` | 485,500 m³ total |
| `BC-SAW-1064` | 1,245,610 m³ total |
| `BC-PAP-938` | 63,000 m³ total |
| Objective | **80,396,493 CAD** |
| Termination | **optimal** |
| Solve time | 8.7 s |
| Build time | 243.9 s |

Destination totals over 10 years match the targets exactly. Annual total
live ranges **271,384–274,439 m³** (99.4–100.6% of AAC). Annual deciduous
volume ranges **4,773–7,828 m³** around the 6,300 m³/yr partition because of
block-size granularity; the 10-year deciduous total is exactly 63,000 m³.

## Caveats

- The 13,948-block pool is a tactical screen, not the full 178,778-block
  model universe.
- The route graph has 1,301 components; the 1,298 component bridges are
  indicative.
- VQO, adjacency, community interface/watershed, spotted owl/marbled
  murrelet, UWR, OGMA/old-seral, WTR, riparian/ESA, and Clayoquot/east-west/
  Gulf Islands constraints are **deferred**, not satisfied.
- NRL (8,038 m³/yr), variable retention (-18%/-40%), and root-disease
  adjustments are not applied.
- The 2015 DPKG has no live/dead partition; the 6,300 m³/yr deciduous NRFL is
  modelled as a partition.

## Evidence

- `runtime/industrial/tsa38_setup/verification.json`
- `runtime/industrial/tsa38_setup/constraint_register.json`
- `scenarios/industrial/tsa38_tactical/candidate_blocks.csv`
- `scenarios/industrial/tsa38_tactical/block_routes.csv`
- `scenarios/industrial/tsa38_tactical/route_summary.json`
- `scenarios/industrial/tsa38_tactical/scenario.yaml`
- `tsa-instances-consistent/tsa-38/ws4/build/tsa38_tactical/summary.json`
- `tsa-instances-consistent/tsa-38/ws4/build/tsa38_tactical/out/result.json`

## Next steps

1. Fetch the deferred spatial payloads and apply the constraints.
2. Add NRL, variable retention, and root-disease verification to a full
   NDY/strategic run.
3. Run the full 178,778-block universe or a larger candidate pool.
4. Start the next available TSA using the same runbook.
