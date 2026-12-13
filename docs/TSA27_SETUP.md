# TSA 27 setup — Revelstoke

Status: **10-year tactical plan complete**. The July 2011 AAC rationale and
November 2009 TSR #4 data package are local. The AAC is 225,000 m³/yr from
2011-07-28; the determination has no AAC partitions.

## Basic facts

| Item | Value |
|---|---:|
| TSA | 27 — Revelstoke |
| Region | South |
| AAC from 2011-07-28 | **225,000 m³/yr** |
| AAC partitions | **none** |
| Base case initial level | 207,000 m³/yr |
| Rationale-adjusted initial | 226,000 m³/yr |
| Base case mid-term | 135,900 m³/yr |
| Long-term level | 240,500 m³/yr |
| Analysis area | 527,005 ha |
| CFLB | 236,126 ha |
| 2011 rationale THLB | 57,908 ha |
| Instance THLB | 51,454 ha |
| Instance AFLB | 216,217 ha |
| Model blocks | 35,683 |
| Model universe rows | 8,144 |
| Scheduled blocks (TSR) | 4,166 |
| Scheduled blocks with geometry | 3,793 |
| Candidate pool | 3,142 conifer-leading blocks |

The instance scales the official 2009 THLB layer down to the 2022 Table 14
target: 51,454 ha THLB versus 57,908 ha in the rationale. The plan uses the
smaller instance THLB, which is conservative. The rationale's base-case
narrative also cites 78,018 ha, but that is an intermediate/operable figure,
not the final THLB.

## Adopted assumptions

| Item | Value |
|---|---|
| Mills | **BC-SAW-281** (Revelstoke, Gorman/Downie), **BC-SAW-1704** (Revelstoke, Joe Kozek), **BC-SAW-704** (Malakwa, Hyde) |
| Live/dead | No live/dead partition; the AAC includes dead potential but the compiled-tsr is a live-volume model |
| AAC | **225,000 m³/yr** |
| Partitions | **none** |
| Horizon | **10-year first period**, 2026–2035 |
| Candidate pool | All 3,142 scheduled conifer-leading blocks with geometry and positive live volume |
| Transport | three-mill route with one spur per block and component bridges |

Mill targets:

| Mill | Target (m³/yr) |
|---|---:|
| `BC-SAW-281` | 179,619 |
| `BC-SAW-1704` | 24,454 |
| `BC-SAW-704` | 20,927 |
| **Total** | **225,000** |

Targets are proportional to the three mills' capacities (423,352, 57,636 and
49,323 m³/yr). Two small local specialty mills (`BC-SAW-1700`, `BC-SAW-730`)
are excluded.

## Constraint register

`docs/TSA27_CONSTRAINTS.md` and
`runtime/industrial/tsa27_setup/constraint_register.json` record the Revelstoke
stack:

| Group | Count | Status |
|---|---:|---|
| Embedded THLB netdowns | 13 | **embedded** in the official THLB; do not reapply |
| Applied constraints | 5 | AAC, three mills, 10-year plan, native TSR ages/utilization, multi-mill route |
| Deferred spatial layers | 9 | OGMA/MOGMA, caribou, UWR, VQO, grizzly, wildlife tree retention, problem forest types, deciduous-leading stands, riparian/trails/cultural |
| Deferred aspatial constraints | 7 | deciduous volume, VRI audit, dead potential, managed-stand age/genetic gain, hemlock harvest decline, climate/cumulative effects, harvest performance |
| Not modelled | 4 | partial harvesting, future forest health, carbon, community-watershed ECA |

The **OGMA/MOGMA, caribou, UWR and VQO layers** are the main deferred spatial
constraints. The AAC already embeds the VRI-audit, dead-potential, deciduous and
managed-stand adjustments; the tactical plan does not reapply them.

## Candidate pool and route

| Item | Value |
|---|---:|
| Candidate blocks | **3,142** |
| Candidate live volume | **7.92M m³** |
| Candidate area | **31,491 ha** |
| Full pool | 3,247 blocks / 8.13M m³ / 32,515 ha |
| Deciduous-leading blocks excluded | 105 |
| Component bridges | **102** |
| Bridge length | **18.8 km** (max 1.3 km) |
| Spur length | **3,215.0 km** |
| Road components | 105 |
| Mills | 3 |

The **3,215 km of spurs** reflects the dispersed blocks; the 102 component
bridges are straight-line connectors costed as potential road, not surveyed
bridges. Transport is **21.6%** of the objective.

## 10-year FHOPS tactical plan

| KPI | Value |
|---|---:|
| Planning units | 3,142 |
| Options / transport arcs | 3,142 / 9,426 |
| Sawlog production | **2,250,000 m³** |
| Annual production | **225,000 m³/yr** (exact every year) |
| `BC-SAW-281` | 1,796,190 m³ total |
| `BC-SAW-1704` | 244,540 m³ total |
| `BC-SAW-704` | 209,270 m³ total |
| Objective | **48,388,328 CAD** |
| Termination | **optimal** |
| Solve time | 1.6 s |
| Build time | 6.5 s |

Mill consumption and destination totals match exactly every year, with zero
inventory carryover.

## Caveats

- **The instance THLB is 51,454 ha, not the 57,908 ha in the 2011 rationale.**
  The instance scales the official 2009 layer down to the 2022 Table 14 target.
  The plan is conservative on land base, but the AAC of 225,000 m³/yr is based
  on the larger rationale THLB.
- **373 of 4,166 scheduled blocks (9%) lack geometry** and are excluded. A
  further 546 blocks have zero live volume, and 105 are deciduous-leading. The
  candidate pool is 3,142 of 4,166 scheduled blocks.
- **The AAC of 225,000 is above the base-case initial 207,000**, but the
  rationale's VRI-audit, dead-potential and managed-stand adjustments imply
  about 226,000 m³/yr.
- **No AAC partitions.** Dead potential (3.7–5.1% of green volume in stands
  older than 60 years) is embedded in the AAC but not separately attributed in
  the live-volume model.
- **Deciduous-leading stands are excluded**, but mixed stands may still carry
  some deciduous volume; the rationale's 2.6–3.5% short-term overestimate is not
  fully removed.
- OGMA/MOGMA (23,000 ha old + 11,000 ha mature-plus-old tightly constrained),
  caribou (18,909 ha), UWR, VQO (16,222 ha / 28% of THLB), grizzly buffers,
  wildlife tree retention, problem forest types and riparian/trail/cultural
  values are **deferred**, not satisfied.
- The **3,215 km of spurs** and 18.8 km of bridges are severe; route costs are
  indicative.
- Two small specialty mills are excluded from the three-mill set.

## Evidence

- `runtime/industrial/tsa27_setup/verification.json`
- `runtime/industrial/tsa27_setup/constraint_register.json`
- `data/tsr_reference/tsa-27/27ts11ra.pdf`
- `data/tsr_reference/tsa-27/Revelstoke_TSR4_Data_Package_23_Nov_09.pdf`
- `scenarios/industrial/tsa27_tactical/route_summary.json`
- `tsa-instances-consistent/tsa-27/ws4/build/tsa27_tactical/summary.json`

## Next steps

1. Fetch the OGMA/MOGMA, caribou, UWR, VQO, grizzly, wildlife tree retention,
   riparian/watershed, trail and cultural heritage payloads.
2. Reconcile the 51,454 ha instance THLB with the 57,908 ha rationale THLB and
   the 2022 Table 14 target.
3. Add deciduous-volume, VRI-audit, dead-potential, managed-stand age/genetic
   gain, hemlock harvest decline, climate/cumulative effects and harvest
   performance to a full NDY/strategic run.
4. Confirm the three-mill set and the 3,215 km spur estimate.
5. No buildable TSA instances remain; TSA 46 and 47 are data-blocked.
