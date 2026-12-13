# TSA 45 setup — Cascadia

Status: **10-year tactical conifer plan complete**. The four BCTS business-area
partitions are documented but not spatially enforced. The plan is a volume/route
screen, not a spatial harvest schedule.

## Basic facts

| Item | Value |
|---|---:|
| TSA | 45 — Cascadia |
| Region | South |
| AAC | **346,920 m³/yr** |
| Effective date | 2020-01-23 |
| TSA area | 321,158 ha |
| AFLB | 215,437 ha |
| THLB | 86,258 ha |
| Model status | full |
| Model blocks | 57,080 |
| Base-case schedule | 20 × 10-year periods, **60,443,315 m³** |
| Base-case first-period rate | **342,217 m³/yr** |
| Base-case later rate | **293,000 m³/yr** |
| Base-case scheduled blocks | 3,248 |
| Base case vs AAC | 0.986× in period 1 |

The 2020 AAC was adjusted from 356,230 to 346,920 m³/yr by the Section 173
order for the Kitsumkalum-Kitselas Designated Area. The AAC rationale was
obtained and saved as `data/tsr_reference/tsa-45/45tsra_2020.pdf`.

## Adopted assumptions

| Item | Value |
|---|---|
| Mills | **BC-SAW-810, BC-SAW-697, BC-SAW-506, BC-SAW-1009** |
| Live/dead | No live/dead partition; **dead potential excluded** per the rationale |
| AAC | **346,920 m³/yr** |
| Business-area partitions | TKO / TOC / TCC / TSK documented but deferred spatially |
| Horizon | **10-year first period**, 2026–2035 |
| Candidate pool | 2,796 conifer-leading scheduled blocks with geometry |
| Transport | four-mill route with one spur per block and component bridges |

Mill targets:

| Mill | Target (m³/yr) |
|---|---:|
| `BC-SAW-810` | 69,031 |
| `BC-SAW-697` | 55,224 |
| `BC-SAW-506` | 155,607 |
| `BC-SAW-1009` | 67,058 |
| **Total** | **346,920** |

## AAC partitions

The January 2020 rationale partitions the original 356,230 m³/yr across four
BCTS business areas. Scaled to the current 346,920 m³/yr:

| Business area | 2020 partition | Scaled current |
|---|---:|---:|
| TKO Kootenay | 101,420 | **98,769** |
| TOC Okanagan-Columbia | 63,000 | **61,354** |
| TCC Cariboo-Chilcotin | 65,740 | **64,022** |
| TSK Skeena | 126,070 | **122,775** |
| **Total** | **356,230** | **346,920** |

The tactical plan meets the aggregate AAC. Business-area membership is not
assigned, so the four partitions are deferred spatially.

## Constraint register

`docs/TSA45_CONSTRAINTS.md` and
`runtime/industrial/tsa45_setup/constraint_register.json` record the Cascadia
stack:

| Group | Count | Status |
|---|---:|---|
| Embedded THLB netdowns | 13 | **embedded** in the official THLB; do not reapply |
| Applied constraints | 6 | aggregate AAC, dead-potential exclusion, four mills, 10-year plan, native TSR ages, multi-mill route |
| Deferred spatial layers | 7 | business-area partitions, OGMA/seral, VQO, adjacency, riparian/WTR, UWR/wildlife, community watersheds |
| Deferred aspatial constraints | 2 | unsalvaged losses, variable retention |
| Not modelled | 1 | business-area spatial partition enforcement |

The deferred layers are documented, not satisfied. The local dataset contains
the AAC rationale, model universe and THLB; the VQO/OGMA/riparian/UWR/WTR/
business-area/community-watershed layers are not local.

## Candidate pool and route

| Item | Value |
|---|---:|
| Candidate blocks | **2,796** |
| Candidate live volume | **14.85M m³** |
| Candidate area | **61,235 ha** |
| Component bridges | **182** |
| Bridge length | **158.5 km** (max 4.75 km) |
| Spur length | **955.7 km** |
| Road components | 185 |
| Mills | 4 |

The 182 component bridges are straight-line connectors costed as potential
road, not surveyed bridges. Route costs are indicative.

## 10-year FHOPS tactical plan

| KPI | Value |
|---|---:|
| Planning units | 2,796 |
| Options / transport arcs | 2,796 / 11,184 |
| Conifer production | **3,469,200 m³** |
| Annual live | **346,920 m³/yr** (exact every year) |
| `BC-SAW-810` | 690,310 m³ total |
| `BC-SAW-697` | 552,240 m³ total |
| `BC-SAW-506` | 1,556,070 m³ total |
| `BC-SAW-1009` | 670,580 m³ total |
| Objective | **216,352,323 CAD** |
| Termination | **optimal** |
| Solve time | 1.55 s |
| Build time | 5.4 s |

Destination totals over 10 years match the targets exactly.

## Caveats

- The **four BCTS business-area partitions** are not spatially enforced; the
  model meets the aggregate AAC only.
- The 2,796-block pool is a tactical screen, not the full 57,080-block model
  universe.
- Deciduous-leading blocks are excluded; dead potential is excluded per the
  rationale.
- VQO, OGMA/seral, adjacency, riparian/WTR, UWR/wildlife, and community
  watershed constraints are **deferred**, not satisfied.
- Unsalvaged losses and variable retention are not applied.
- The route graph has 185 components; the 182 component bridges are
  indicative.

## Evidence

- `runtime/industrial/tsa45_setup/verification.json`
- `runtime/industrial/tsa45_setup/constraint_register.json`
- `data/tsr_reference/tsa-45/45tsra_2020.pdf`
- `data/tsr_reference/tsa-45/45tsra_2020.txt`
- `scenarios/industrial/tsa45_tactical/candidate_blocks.csv`
- `scenarios/industrial/tsa45_tactical/block_routes.csv`
- `scenarios/industrial/tsa45_tactical/route_summary.json`
- `scenarios/industrial/tsa45_tactical/scenario.yaml`
- `tsa-instances-consistent/tsa-45/ws4/build/tsa45_tactical/summary.json`
- `tsa-instances-consistent/tsa-45/ws4/build/tsa45_tactical/out/result.json`

## Next steps

1. Assign blocks to the four BCTS business areas and enforce the partitions
   spatially.
2. Fetch the deferred spatial payloads and apply the constraints.
3. Add unsalvaged losses and variable retention to a full NDY/strategic run.
4. Start the next available TSA using the same runbook.
