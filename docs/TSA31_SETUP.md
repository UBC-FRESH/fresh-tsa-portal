# TSA 31 setup — Soo

Status: **10-year tactical plan complete** with a documented helicopter-
partition proxy. The plan is a volume/route screen, not a spatial harvest
schedule.

## Basic facts

| Item | Value |
|---|---:|
| TSA | 31 — Soo |
| Region | Coast |
| AAC | **368,276 m³/yr** |
| Effective date | 2023-04-20 |
| TSA area | 1,098,894 ha |
| AFLB | 266,517 ha |
| THLB | 93,144 ha |
| Model status | full |
| Model blocks | 27,232 |
| Base-case schedule | 20 × 10-year periods, **113,601,197 m³** |
| Base-case first-period target | **503,000 m³/yr** |
| Base-case scheduled blocks | 4,781 |
| Base case vs AAC | 1.366× |

The base case starts at 503,000 m³/yr, above the 368,276 AAC, so it is a
diagnostic rather than an AAC-compliant plan.

## Adopted assumptions

| Item | Value |
|---|---|
| Mills | **Option A local coastal**: `BC-SAW-718`, `BC-PAP-589`, `BC-PLY-24`, `BC-SAW-992` |
| Live/dead | **100% live**; the 2008 DPKG has no live/dead partition |
| Horizon | **10-year first period**, 2026–2035 |
| AAC | 368,276 m³/yr |
| Helicopter partition | **17.9% of AAC = 65,900 m³/yr**, documented volume proxy |
| Candidate pool | 3,491 scheduled blocks with positive live volume |
| Transport | multi-mill route with one spur per block and component bridges |

Mill targets:

| Mill | Target (m³/yr) |
|---|---:|
| `BC-SAW-718` | 21,748 |
| `BC-PAP-589` | 253,978 |
| `BC-PLY-24` | 13,964 |
| `BC-SAW-992` | 12,686 |
| `HELI_PARTITION` | 65,900 |
| **Total** | **368,276** |

## Helicopter partition proxy

The 2008 DPKG specifies at least 90,000 m³ (17.9%) of the old 503,000 m³ AAC
as attributable to helicopter-operable land base. At the current AAC, the
proportional share is **65,900 m³/yr**.

The local dataset has no helicopter operability code (`H`) field, so the plan
uses a documented proxy:

- eligible blocks: `BA`, `HW`, `HM`, `B`, `BL`, `DR`, `ACT`, `EP`, `MB`, `PLC`,
  `PL`, `PW`-leading stands;
- select with seed 42 until **17.9% of the scheduled live volume** (4.336M m³)
  is assigned;
- enforce the annual share with a separate `sawlog_heli` product and a
  `HELI_PARTITION` facility.

This is a **volume partition proxy**, not a spatial helicopter land base.

## Constraint register

`docs/TSA31_CONSTRAINTS.md` and
`runtime/industrial/tsa31_setup/constraint_register.json` record the Soo
stack:

| Group | Count | Status |
|---|---:|---|
| Embedded THLB netdowns | 14 | **embedded** in the official THLB; do not reapply |
| Applied constraints | 6 | AAC/100% live, option A mills, 10-year plan, helicopter proxy, native TSR ages, multi-mill route |
| Deferred spatial layers | 10 | VQC, IRM/opening size, watershed, spotted owl, marbled murrelet, UWR, OGMA, WTR, riparian/ESA, helicopter operability |
| Deferred aspatial constraints | 4 | NRL 34,000 m³/yr, deciduous exclusion, variable retention, pulp/grade split |
| Not modelled | 1 | spotted owl matrix phase-out priority |

The deferred spatial layers are documented, not satisfied. The local dataset
contains the model universe and THLB; the VQC/OGMA/riparian/watershed/spotted
owl/marbled murrelet/UWR/WTP/helicopter layers are not local.

## Candidate pool and route

| Item | Value |
|---|---:|
| Candidate blocks | **3,491** |
| Candidate live volume | **24.21M m³** |
| Candidate area | **56,328 ha** |
| Helicopter blocks | **789** |
| Helicopter volume | **4.336M m³** (17.91%) |
| Component bridges | **363** |
| Bridge length | **44.5 km** (max 1.35 km) |
| Spur length | **1,171.7 km** |
| Road components | 366 |
| Real mills | 4 |

The 363 component bridges are straight-line connectors costed as potential
road, not surveyed bridges. Route costs are indicative.

## 10-year FHOPS tactical plan

| KPI | Value |
|---|---:|
| Planning units | 3,491 |
| Options / transport arcs | 3,491 / 11,597 |
| Ground sawlog | **3,023,760 m³** |
| Helicopter volume | **659,000 m³** |
| Total live | **3,682,760 m³** |
| Annual live | **368,276 m³/yr** |
| `BC-SAW-718` | 217,480 m³ total |
| `BC-PAP-589` | 2,539,780 m³ total |
| `BC-PLY-24` | 139,640 m³ total |
| `BC-SAW-992` | 126,860 m³ total |
| `HELI_PARTITION` | 659,000 m³ total |
| Objective | **106,593,961 CAD** |
| Termination | **optimal** |
| Solve time | 2.1 s |
| Build time | 17.8 s |

Each destination total over 10 years matches its target exactly. Annual total
live ranges **353,157–383,395 m³** (95.9–104.1% of AAC); annual helicopter
volume ranges **62,605–69,195 m³** (95.0–105.0% of the 65,900 target). Both
are within a ±5% band.

## Caveats

- The helicopter partition is a **volume proxy**. The operability code `H`
  layer is not local; the proxy should be replaced when available.
- The 3,491-block pool is the full scheduled block set, but the tactical
  model is not a spatial harvest schedule.
- The route graph has 366 components; the 363 component bridges are
  indicative.
- VQC, IRM/opening size, watershed, spotted owl, marbled murrelet, UWR,
  OGMA, WTR, and riparian/ESA constraints are **deferred**, not satisfied.
- NRL (34,000 m³/yr), deciduous exclusion, variable retention, and the
  pulp/grade split are not applied.
- The 100% live assumption should be confirmed against the current AAC
  rationale if one exists.

## Evidence

- `runtime/industrial/tsa31_setup/verification.json`
- `runtime/industrial/tsa31_setup/constraint_register.json`
- `scenarios/industrial/tsa31_tactical/candidate_blocks.csv`
- `scenarios/industrial/tsa31_tactical/block_routes.csv`
- `scenarios/industrial/tsa31_tactical/route_summary.json`
- `scenarios/industrial/tsa31_tactical/scenario.yaml`
- `tsa-instances-consistent/tsa-31/ws4/build/tsa31_tactical/summary.json`
- `tsa-instances-consistent/tsa-31/ws4/build/tsa31_tactical/out/result.json`

## Next steps

1. Replace the helicopter proxy with the operability code `H` layer.
2. Fetch the deferred spatial payloads and apply the constraints.
3. Add NRL, deciduous exclusion, and variable retention to a full
   NDY/strategic run.
4. Start TSA 32 using the same runbook.
