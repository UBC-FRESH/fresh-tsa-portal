# TSA 25 setup — Haida Gwaii

Status: **10-year tactical plan complete**. The October 2020 AAC rationale and
November 2011 data package are local. The current AAC is 272,061 m³/yr from
2021-09-28 after FNWL N1G; the October 2020 AAC was 398,000 m³/yr with a
145,000 m³/yr red/yellow cedar cap.

## Basic facts

| Item | Value |
|---|---:|
| TSA | 25 — Haida Gwaii |
| Region | Coast |
| AAC from 2021-09-28 | **272,061 m³/yr** |
| 2020 AAC | 398,000 m³/yr |
| 2020 red/yellow cedar cap | 145,000 m³/yr |
| Historical cedar harvest (2013–2019) | 226,530 m³/yr |
| Plan cedar-leading harvest | 36,685 m³/yr |
| TSA area | 4,183,252 ha administrative; 339,063 ha management area |
| AFLB | 286,964 ha |
| THLB | 91,091 ha |
| Model blocks | 405,882 |
| Scheduled blocks (BTC) | 68,307 |
| Candidate sample | 20,000 blocks |

The 2021 FNWL adjustment reduced the AAC from 398,000 to 272,061; the
post-adjustment cedar cap is not documented.

## Adopted assumptions

| Item | Value |
|---|---|
| Mills | **BC-SAW-5** (Port Clements), **BC-SAW-1316** (Port Clements) |
| Live/dead | No live/dead partition; red/yellow cedar cap instead |
| AAC | **272,061 m³/yr** |
| Cedar cap | 145,000 m³/yr (2020), deferred |
| Horizon | **10-year first period**, 2026–2035 |
| Candidate pool | 20,000-block random sample of 63,785 BTC blocks with positive live volume |
| Transport | two-mill route with one spur per block and component bridges |

Mill targets:

| Mill | Target (m³/yr) |
|---|---:|
| `BC-SAW-5` | 257,163 |
| `BC-SAW-1316` | 14,898 |
| **Total** | **272,061** |

## Constraint register

`docs/TSA25_CONSTRAINTS.md` and
`runtime/industrial/tsa25_setup/constraint_register.json` record the Haida Gwaii
stack:

| Group | Count | Status |
|---|---:|---|
| Embedded THLB netdowns | 13 | **embedded** in the official THLB; do not reapply |
| Applied constraints | 5 | AAC, two mills, 10-year plan, native TSR ages/utilization, multi-mill route |
| Deferred spatial layers | 9 | cedar cap, Mosquito Lake/Slatechuck, karst, VQO, OGMA/old forest, stand-level retention, wildlife, cultural/monumental cedar, isolated areas |
| Deferred aspatial constraints | 7 | woodlots, municipal lands, economic operability, genetic gain, waste/grade 4, undercut, climate/carbon |
| Not modelled | 4 | partial harvesting, future forest health, carbon, community-watershed ECA |

The **cedar cap** and **cedar-representative inventory** are the main gaps. The
compiled BTC species data shows only 36,685 m³/yr of cedar-leading harvest, while
the 2013–2019 average was 226,530 m³/yr.

## Candidate pool and route

| Item | Value |
|---|---:|
| Candidate blocks | **20,000** |
| Candidate live volume | **10.15M m³** |
| Candidate area | **17,711 ha** |
| Component bridges | **325** |
| Bridge length | **61.8 km** (max 4.0 km) |
| Spur length | **16,697.7 km** |
| Road components | 328 |
| Mills | 2 |

The **16,698 km of spurs** reflects the very small, dispersed coastal blocks;
the 325 component bridges are straight-line connectors costed as potential road,
not surveyed bridges. Transport is 36% of the objective.

## 10-year FHOPS tactical plan

| KPI | Value |
|---|---:|
| Planning units | 20,000 |
| Options / transport arcs | 20,000 / 40,000 |
| Sawlog production | **2,720,610 m³** |
| Annual production | **272,061 m³/yr** (exact every year) |
| `BC-SAW-5` | 2,571,630 m³ total |
| `BC-SAW-1316` | 148,980 m³ total |
| Objective | **71,187,192 CAD** |
| Termination | **optimal** |
| Solve time | 10.7 s |
| Build time | 268.4 s |

Mill consumption and destination totals match exactly every year, with zero
inventory carryover.

## Caveats

- **The species data severely undercounts cedar.** The plan harvests
  36,685 m³/yr from cedar-leading blocks, versus a 226,530 m³/yr historical
  average; the 145,000 m³/yr cap is not binding, but the plan is not
  cedar-representative.
- **The post-2021 FNWL cedar cap is undocumented.** The 2020 cap was 145,000
  m³/yr.
- **VRI coverage is sparse** (1,426 Crown vegetated stands / 13,937 ha); the
  model universe is largely imputed.
- Mosquito Lake (2.3% impact), Slatechuck Creek (0.6%), karst, VQO, OGMA/old
  forest, stand-level retention, wildlife, cultural/monumental cedar and
  isolated areas are **deferred**, not satisfied.
- Woodlot Schedule B (−6,000 m³/yr), municipal lands (+1,600 m³/yr), economic
  operability (−3.4% low-price), genetic gain, waste/grade 4, undercut and
  climate are embedded in the AAC but not applied.
- The candidate pool is a 20,000-block sample of 63,785 blocks, not the full
  68,307-block BTC schedule.
- The **16,698 km of spurs** is severe; route costs are indicative.

## Evidence

- `runtime/industrial/tsa25_setup/verification.json`
- `runtime/industrial/tsa25_setup/constraint_register.json`
- `data/tsr_reference/tsa-25/HG_MU_ra_2020.pdf`
- `data/tsr_reference/tsa-25/Haida_Gwaii_TSR_data_package_nov_2011.pdf`
- `scenarios/industrial/tsa25_tactical/route_summary.json`
- `tsa-instances-consistent/tsa-25/ws4/build/tsa25_tactical/summary.json`

## Next steps

1. Resolve the post-2021 FNWL cedar cap and obtain a cedar-representative
   inventory/species layer.
2. Fetch the Mosquito Lake/Slatechuck, karst, VQO, OGMA/old-forest,
   stand-level retention, wildlife, cultural/monumental cedar and isolated-area
   payloads.
3. Add woodlot, municipal, economic-operability, genetic-gain, waste/grade 4,
   undercut and climate adjustments to a full NDY/strategic run.
4. Confirm the two-mill set and the 16,698 km spur estimate.
5. Start the next available TSA using the same runbook.
