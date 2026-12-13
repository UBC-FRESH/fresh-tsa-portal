# TSA 44 setup — Pacific

Status: **10-year tactical plan complete** with a helicopter-partition proxy.
Clayoquot Sound and EBM partitions are deferred. The plan is a volume/route
screen, not a spatial harvest schedule.

## Basic facts

| Item | Value |
|---|---:|
| TSA | 44 — Pacific |
| Region | Coast |
| AAC | **845,286 m³/yr** |
| Effective date | 2020-06-01 |
| TSA area | 698,058 ha |
| AFLB | 393,559 ha |
| THLB | 102,187 ha |
| Model status | full |
| Model blocks | 84,599 |
| Base-case schedule | 20 × 10-year periods, **123,398,570 m³** |
| Base-case first-period rate | **688,298 m³/yr** |
| Base-case later rate | **612,000 m³/yr** |
| Base-case scheduled blocks | 27,038 |
| Base case vs AAC | 0.814× in period 1 |

The base case starts below the AAC and settles at about 612,000 m³/yr.

## Adopted assumptions

| Item | Value |
|---|---|
| Mills | **Option A**: `BC-SAW-488` (Harmac), `BC-SAW-1467`, `BC-SAW-905` |
| Live/dead | **No live/dead partition** in the 2016/2017 DPKG |
| Helicopter partition | **58,450 m³/yr** (2016 analysis short-term forecast) |
| Conventional remainder | **786,836 m³/yr** |
| Clayoquot / EBM | Deferred; volume carried in the conventional total |
| Deciduous | Deciduous-leading stands excluded from the THLB |
| Horizon | **10-year first period**, 2026–2035 |
| Candidate pool | 13,064 blocks: 3,064 heli + 10,000 conventional |
| Transport | multi-mill route with one spur per block and component bridges |

Mill targets:

| Mill | Product | Target (m³/yr) |
|---|---|---:|
| `BC-SAW-488` | conventional | 740,624 |
| `BC-SAW-1467` | conventional | 25,250 |
| `BC-SAW-905` | conventional | 20,962 |
| `HELI_PARTITION` | helicopter | 58,450 |
| **Total** | | **845,286** |

## Constraint register

`docs/TSA44_CONSTRAINTS.md` and
`runtime/industrial/tsa44_setup/constraint_register.json` record the Pacific
stack:

| Group | Count | Status |
|---|---:|---|
| Embedded THLB netdowns | 16 | **embedded** in the official THLB; do not reapply |
| Applied constraints | 5 | AAC/helicopter partition, option A mills, 10-year plan, native TSR ages, multi-mill route |
| Deferred spatial layers | 10 | Clayoquot, EBM, VQO, adjacency, hydrology, UWR/murrelet/grizzly, old growth/seral, WTR, riparian/ESA, helicopter operability |
| Deferred aspatial constraints | 2 | NRL 18,057 m³/yr, high-retention yield reduction |
| Not modelled | 1 | cultural cedar supply |

The deferred layers are documented, not satisfied. The local dataset contains
the model universe and THLB; the VQO/OGMA/riparian/UWR/murrelet/grizzly/WTR/
Clayoquot/EBM/helicopter layers are not local.

## Candidate pool and route

| Item | Value |
|---|---:|
| Candidate blocks | **13,064** |
| Candidate live volume | **15.49M m³** |
| Candidate area | **44,979 ha** |
| Helicopter blocks / volume | **3,064 / 4.09M m³** |
| Conventional blocks / volume | **10,000 / 11.40M m³** |
| Component bridges | **323** |
| Bridge length | **1,750.7 km** (max 121.0 km) |
| Spur length | **4,619.7 km** |
| Road components | 326 |
| Mills | 3 real mills + helicopter partition |

**Severe route data-quality flag:** 323 component bridges / 1,750.7 km, with a
121.0 km maximum. The source road network already contains 51 km and 37 km
connector bridges. These are not surveyed bridges; route costs are indicative
and the graph must be rebuilt before operational use.

## 10-year FHOPS tactical plan

| KPI | Value |
|---|---:|
| Planning units | 13,064 |
| Options / transport arcs | 13,064 / 33,064 |
| Conventional | **7,868,360 m³** |
| Helicopter | **584,500 m³** |
| Total live | **8,452,860 m³** |
| Average annual | **845,286 m³/yr** |
| `BC-SAW-488` | 7,406,240 m³ total |
| `BC-SAW-1467` | 252,500 m³ total |
| `BC-SAW-905` | 209,620 m³ total |
| `HELI_PARTITION` | 584,500 m³ total |
| Objective | **433,247,734 CAD** |
| Termination | **optimal** |
| Solve time | 8.5 s |
| Build time | 212.2 s |

Destination totals over 10 years match the targets exactly. Annual total live
ranges **816,287–869,798 m³** (96.6–102.9% of AAC).

## Caveats

- The **Clayoquot Sound partition** (short-term 15,920 m³/yr) and **EBM
  partition** (11,544 ha) are deferred; their volume is carried in the
  conventional total, not spatially separated.
- The helicopter partition is a **9,367-ha species-based proxy**, not a
  spatial helicopter operability layer.
- The route graph is severely fragmented; the 1,750.7 km of component bridges
  makes the transport objective indicative only.
- VQO, adjacency, hydrology, UWR/marbled murrelet/grizzly, old growth/seral,
  WTR, and riparian/ESA constraints are **deferred**, not satisfied.
- NRL (18,057 m³/yr) and the high-retention yield reduction are not applied.
- Deciduous-leading stands are excluded per the DPKG.

## Evidence

- `runtime/industrial/tsa44_setup/verification.json`
- `runtime/industrial/tsa44_setup/constraint_register.json`
- `scenarios/industrial/tsa44_tactical/candidate_blocks.csv`
- `scenarios/industrial/tsa44_tactical/block_routes.csv`
- `scenarios/industrial/tsa44_tactical/route_summary.json`
- `scenarios/industrial/tsa44_tactical/scenario.yaml`
- `tsa-instances-consistent/tsa-44/ws4/build/tsa44_tactical/summary.json`
- `tsa-instances-consistent/tsa-44/ws4/build/tsa44_tactical/out/result.json`

## Next steps

1. Rebuild the TSA 44 road graph; the component-bridge lengths are not
   production-grade.
2. Fetch the deferred spatial payloads and apply the constraints.
3. Add NRL and the high-retention yield reduction to a full NDY/strategic run.
4. Start the next available TSA using the same runbook.
