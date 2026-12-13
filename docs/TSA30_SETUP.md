# TSA 30 setup — Fraser

Status: **10-year tactical live plan complete**. The adopted assumptions are
option A mills, 100% live, and a 10-year first period. The plan is a
tactical volume/route screen, not a spatial harvest schedule.

## Basic facts

| Item | Value |
|---|---:|
| TSA | 30 — Fraser |
| Region | Coast |
| AAC | **1,220,808 m³/yr** |
| Effective date | 2019-08-06 |
| TSA area | 1,648,748 ha |
| AFLB | 816,847 ha |
| THLB | 250,405 ha |
| Model status | full |
| Model blocks | 103,735 |
| Base-case schedule | 20 × 10-year periods, **252,045,333 m³** |
| Base-case rate | **1,260,000 m³/yr** |
| Base-case scheduled blocks | 26,118 |
| Base-case vs AAC | 1.032× |

The base case is volume-paced at 1.26M m³/yr, slightly above the 1.2208M AAC.

## Adopted assumptions

| Item | Value |
|---|---|
| Mills | **Option A**: `BC-SAW-23`, `BC-SAW-695`, `BC-SAW-1703`, `BC-SAW-363`, `BC-SAW-488` |
| Live/dead | **100% live**; the May 2003 DPKG has no live/dead partition |
| Horizon | **10-year first period**, 2026–2035 |
| AAC | 1,220,808 m³/yr |
| Mill targets | capacity-proportional, see below |
| Candidate pool | 8,000-block sample of the 26,118 base-case scheduled blocks |
| Transport | multi-mill route with one spur per block and component bridges |

Mill targets:

| Mill | Target (m³/yr) |
|---|---:|
| `BC-SAW-23` | 658,700 |
| `BC-SAW-695` | 308,765 |
| `BC-SAW-1703` | 95,511 |
| `BC-SAW-363` | 55,303 |
| `BC-SAW-488` | 102,529 |
| **Total** | **1,220,808** |

## Constraint register

`docs/TSA30_CONSTRAINTS.md` and
`runtime/industrial/tsa30_setup/constraint_register.json` record the Fraser
stack:

| Group | Count | Status |
|---|---:|---|
| Embedded THLB netdowns | 14 | **embedded** in the official THLB; do not reapply |
| Applied constraints | 5 | AAC/100% live, option A mills, 10-year plan, native TSR ages, multi-mill route |
| Deferred spatial layers | 8 | VQO, IRM adjacency, community watershed, spotted owl LTOH, winter range, old-seral, WTR, riparian/ESA verification |
| Deferred aspatial constraints | 2 | NRL 18,425 m³/yr, variable retention |
| Not modelled | 1 | second-growth harvest priority (Table 15) |

The deferred spatial layers are documented, not satisfied. The local TSA 30
payload contains the model universe, AFLB/LHLB checkpoints, and a single
THLB layer; the VQO/OGMA/riparian/watershed/spotted-owl/winter-range/LU-BEC
layers are not local.

## Candidate pool and route

The plan uses an 8,000-block random sample (seed 42) of the 26,118 base-case
scheduled blocks:

| Item | Value |
|---|---:|
| Candidate blocks | **8,000** |
| Candidate live volume | **23.76M m³** |
| Candidate area | **74,272 ha** |
| Pool vs 10-year demand | 1.95× |
| Component bridges | **772** |
| Bridge length | **237.3 km** (max 4.25 km) |
| Spur length | **5,840 km** |
| Road components | 775 |
| Mills | 5 |

The 772 component bridges are straight-line connectors costed as potential
road, not surveyed bridges. Route costs are indicative.

## 10-year FHOPS tactical plan

| KPI | Value |
|---|---:|
| Planning units | 8,000 |
| Options / transport arcs | 8,000 / 40,000 |
| Live production | **12,208,080 m³** |
| Annual live (10-year average) | **1,220,808 m³/yr** |
| `BC-SAW-23` | 6,587,000 m³ total |
| `BC-SAW-695` | 3,087,650 m³ total |
| `BC-SAW-1703` | 955,110 m³ total |
| `BC-SAW-363` | 553,030 m³ total |
| `BC-SAW-488` | 1,025,290 m³ total |
| Objective | **317,546,034 CAD** |
| Termination | **optimal** |
| Solve time | 6.0 s |
| Build time | 43.7 s |

Each mill total over 10 years matches its target exactly. Annual production
ranges 1,206,040–1,235,576 m³ (98.8–101.2% of AAC), within a ±5% even-flow
band. The model is a weighted delivered-cost minimization; road build/maintain
are embedded in the route cost per m³.

## Caveats

- The 8,000-block pool is a **tactical screen**. It is not the full 103,735-
  block model universe; a larger run should confirm the result.
- The route graph has 775 components. The 772 component bridges are
  indicative.
- Visual, IRM, watershed, spotted owl, winter range, old-seral, WTR, and
  riparian/ESA constraints are **deferred**, not satisfied.
- NRL (18,425 m³/yr) and variable retention are not applied.
- The second-growth harvest priority (Table 15) is not modelled.
- The 100% live assumption should be confirmed against the current AAC
  rationale if one exists.

## Evidence

- `runtime/industrial/tsa30_setup/verification.json`
- `runtime/industrial/tsa30_setup/constraint_register.json`
- `scenarios/industrial/tsa30_tactical/candidate_blocks.csv`
- `scenarios/industrial/tsa30_tactical/block_routes.csv`
- `scenarios/industrial/tsa30_tactical/route_summary.json`
- `scenarios/industrial/tsa30_tactical/scenario.yaml`
- `tsa-instances-consistent/tsa-30/ws4/build/tsa30_tactical/summary.json`
- `tsa-instances-consistent/tsa-30/ws4/build/tsa30_tactical/out/result.json`

## Next steps

1. Run the full 103,735-block universe or a larger candidate pool.
2. Fetch the deferred spatial payloads and apply the constraints.
3. Add NRL and variable retention to a full NDY/strategic run.
4. Start TSA 31 using the same runbook.
