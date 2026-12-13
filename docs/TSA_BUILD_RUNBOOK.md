# TSA build runbook — 37-instance build

## 1. Purpose

This is the working recipe from the TSA 23 rebuild, applied to TSA 29 and every
subsequent buildable TSA. The TSA 29-specific setup and first results are in
`TSA29_SETUP.md`. It covers the data chain, assumptions, scenario definitions,
QA checks, and the mistakes that should not be repeated.

## 2. TSA 23 final assumptions

| Item | Value |
|---|---:|
| AAC | 967,805 m³/yr |
| Live partition | 477,707 m³/yr |
| Mills | `BC-SAW-697` and `BC-SAW-810` |
| TSR horizon | 150 years, 15 periods |
| Even flow | 8.9M m³/period for periods 2–5 |
| WTR | full Schedule 1 LU/BEC lookup; mean 8.36% |
| VQO | P 0.5%, R 2.5%, PR 7.5%, M 20% |
| Lakeshore | B 10%, C 20%, D 30%, E 50% |
| Grassland | 100% post-harvest exclusion, single entry |
| Live/dead | VRI dead volume classes; CC min age 60 |
| FHOPS | tactical-operational MILP primary; daily `solve-heur` secondary |

TSA 23 results:

- max-net: 475,475 m³, 4,344,917 CAD, all caps met;
- full-AAC: 927,245 m³ (95.8%), −7,789,708 CAD;
- NDY 1.5M: 184,155,514 m³, final stock 54,870,932 m³, all caps met;
- Phase C per-polygon constrained: 364 blocks, 6,181,806 m³, 0 scenic and
  0 lakeshore cap exceedances; FHOPS tactical MILP optimal; daily check
  364/364 blocks in 9.47 years with 0 sequencing violations.

## 3. Data chain

1. **TSR data package** — AAC, partitions, THLB netdown factors, WTR/VQO/
   lakeshore/seral objectives.
2. **Patchworks full build** — `forestmodel.xml` and
   `fragments_faib_thlb.parquet` / `fragments.shp`. All block geometry comes
   from the patchworks fragment shapefile.
3. **VRI overlay** — dead volume, THLB, BEC/species attributes. This is a
   subset, not the full block geometry.
4. **Compiled WS4 matrix** — `compiled-tsr` (TSR-calibrated curves) or the
   two-mill variant.
5. **Live/dead matrix** — split natural managed-baseline tracks by VRI dead
   class; add `feature.DeadVolume` and
   `product.HarvestedVolume.managed.Dead.CC`.
6. **Two-mill scenario** — AAC/live partition, mill routes, mill volume
   targets.
7. **Constraint matrix** — WTR, VQO/LMZ, moose/grizzly, grassland, seral.
8. **FHOPS** — tactical-operational MILP on the accepted block set; daily
   `solve-heur` only as a secondary feasibility check.

## 4. Build steps

### 4.1 Live/dead

- Join VRI dead volume on the correct VRI key (source `FEATURE_ID` /
  `SOURCE_FEATURE_ID`), never on the compiled block ID.
- Assign dead classes from the positive dead-volume quantiles on managed
  natural baseline.
- Split tracks; apply class-mean dead volume; add dead feature/product.
- TSA 23 set CC min age 60. TSA 29 should keep its native TSR minimum ages
  unless a policy decision says otherwise.

### 4.2 Block management fractions

- Use the patchworks fragment geometry, not a partial overlay.
- A block is a set of fragments; the spatial fraction is the area-weighted
  sum of fragment intersections. If each block has one fragment, block and
  fragment fractions coincide.
- The block/feature/overlay IDs are different spaces. The correct join is
  source `BLOCK → FEATURE_ID → overlay/shapefile FEATURE_ID`.
- Compute VQO/LMZ/moose/grizzly/grass fractions per feature, then aggregate
  to block.

### 4.3 WTR

- Parse the CCLUP Schedule 1 two-column table correctly; a one-column parse
  loses about half the units.
- Lookup order: exact LU/BEC/group, exact `_na`, prefix, zone-level, unit
  mean, then 7%.
- Record the match type and the fallback count.

### 4.4 VQO/LMZ caps

- TSR data package Table 24 midpoints: P 0.5%, R 2.5%, PR 7.5%, M 20%.
- CCLUP Schedule 2 clearcut: B 10%, C 20%, D 30%, E 50% per 20 years.
- Caps are on productive forested area; use AFLB as the primary denominator
  and THLB as the conservative bound.
- Class-level caps are not a substitute for per-polygon constraints.

### 4.5 Grassland

- 100% post-harvest exclusion, single entry.
- Split grass blocks to a non-forest track at harvest; verify each block is
  harvested at most once.
- Do not use a 5% harvest cap.

### 4.6 Two-mill route

- Filter destinations to the two mills.
- Add one short spur per block to the nearest real-road vertex.
- Add one component bridge per disconnected road component.
- Build route accounts for build/maintain/haul and mill live/dead/yield.
- Targets: total AAC, live partition, mill minimums/maximums, route caps,
  economic net.

### 4.7 Scenarios

- Base case/AAC replay.
- Max-net under the live partition.
- Full-AAC partition replay (diagnostic).
- NDY profile with final stock.
- Phase C ten-year tactical schedule, then FHOPS tactical MILP.

## 5. Mistakes to avoid

1. **Double-counting THLB netdown factors.** Parks, OGMA, WHA, riparian,
   inoperable, low site, non-merchantable, roads, etc. are already in the
   THLB. Do not apply them again spatially.
2. **Joining the overlay `FEATURE_ID` to the compiled block ID.** Compile
   blocks are source `BLOCK`s; the geometry key is the source `FEATURE_ID`.
3. **Using a partial overlay as if it were the full geometry.** TSA 23's
   136,401-feature overlay was a VRI natural-forest subset; the patchworks
   `fragments.shp` had 148,751 features. The 12,337 "unmatched" blocks were
   young planted/openings and residual, with geometry.
4. **Ignoring fragment structure.** Blocks are sets of fragments; compute
   fractions per fragment/feature and aggregate to block.
5. **Confusing block size with VRI stand size.** TSA 23's selected 364 blocks
   averaged 69 ha gross against a 9.6 ha VRI mean because the greedy
   volume-first heuristic picked the large tail. Do not use that heuristic.
6. **Using a greedy block selector for a spatial plan.** It ignores location,
   adjacency, roads, operability, and opening size. Use a MILP/optimizer
   with per-polygon and spatial constraints.
7. **Running FHOPS daily scheduling when the request is tactical-operational
   planning.** Use `fhops plan tactical-operational` for annual block/period,
   mill flow, and fleet-capacity decisions. Use `solve-heur` only as a
   machine/day feasibility check.
8. **Forgetting the dead partition.** A live-only matrix cannot meet an AAC
   that includes dead salvage. TSA 23's live partition 477,707 with total AAC
   967,805; TSA 29's live 1,500,000 with total 2,937,509.
9. **Trusting a route graph without checking components.** TSA 29 has 2,011
   disconnected components and needed 489 km of bridges; that is a data
   quality flag, not a normal spur build.
10. **Using a 200-year TSR benchmark as the AAC scenario.** The TSA 29
    base-case profile runs 3.4M/yr in period 1, above the 2.94M AAC and
    2.27× the 1.5M live partition.

## 6. QA checklist

- [ ] Dataset validation returns 0 problems.
- [ ] Total block area and volume match the source/model universe.
- [ ] Every block has geometry from the patchworks fragment shapefile.
- [ ] AAC/live/dead partition sums match the data package.
- [ ] WTR match counts and fallback share are recorded.
- [ ] VQO/LMZ class caps and per-polygon caps are checked.
- [ ] Grass blocks are single-entry and transition to non-forest.
- [ ] Selected block-size distribution is compared to the VRI distribution.
- [ ] Route graph: linkages per block, component count, bridge km, spur km.
- [ ] Mill volumes meet targets; route build/maintain/haul are reported.
- [ ] FHOPS tactical MILP terminates optimal/feasible; daily check has zero
      sequencing violations.
- [ ] All evidence JSON/CSV paths are written under `runtime/industrial/`.

## 7. TSA 29 setup

TSA 29 is Williams Lake:

| Item | Value |
|---|---:|
| AAC | 2,937,509 m³/yr |
| Live partition | 1,500,000 m³/yr |
| Non-pine expectation | 880,000 m³/yr maximum |
| AFLB | 3,098,168 ha |
| THLB | 1,660,053 ha |
| First-period blocks (TSR base case) | 2,699 |
| First-period live volume | 34,006,461 m³ |
| Live partition per 10-year period | 15,000,000 m³ |

Findings:

- The TSR base-case first period is **2.27× the live partition** and **1.16×
  the AAC**; it is not partition-compliant.
- The TSA 29 two-mill live dataset (`compiled-two-mill-live`) validates with
  0 problems and contains 2,699 blocks.
- The route build for two mills (`BC-SAW-131`, `BC-SAW-1009`) created 2,699
  linkages, 2,011 component bridges, 489 km of bridges, and 2,003 km of
  spurs. The fragmentation is a data-quality flag.
- The first partition optimization attempt did not converge: it stayed near
  33.4M live instead of 1.5M, sent 32.6M to `BC-SAW-131` and 0.76M to
  `BC-SAW-1009`, with route maintenance 32.9M and net −136M. This is a
  target/initial-schedule/route-weight issue, not a proof of infeasibility.
- `compiled-tsr` has no dead product, so the 1.437M/yr dead salvage partition
  is not modeled. A TSA 29 live/dead matrix is required.
- TSA 29 has several block universes: 672,635 compiled-tsr fragments, 527,992
  official model-universe blocks, 508,849 shapefile features, and 329,403 VRI
  checkpoint features. Resolve the block/feature mapping before per-polygon
  constraints.

Status: the TSA 29 live/dead matrix, spatial dead mapping, one-year tactical
partition, dead shelf-life model, and 10-year tactical plan are complete. The
10-year dead target is not supported; see section 9 and
`docs/TSA29_SETUP.md`.

Evidence: `runtime/industrial/tsa29_setup/verification.json`,
`runtime/industrial/tsa29_setup/dead_shelflife.json`,
`scenarios/industrial/tsa29_two_mill_live/assumptions.json`,
`scenarios/industrial/tsa29_two_mill_route/summary.json`.

## 8. Recommended recipe for the remaining TSAs

1. Parameterize the build: TSA code, data package, patchworks output, VRI
   overlay, AAC, live/dead partitions, mill list, route bundle.
2. Use the patchworks fragment shapefile as the geometry authority.
3. Build live/dead first; do not start with a live-only AAC scenario.
4. Build a small first-period two-mill scenario and validate the route graph
   before a full optimization.
5. Use the WS4 optimizer/MILP for block selection; do not use a volume-first
   greedy.
6. Add per-polygon VQO/LMZ constraints at the block/feature level.
7. Use FHOPS tactical-operational MILP as the primary operational plan;
   daily scheduling is a secondary check.
8. Run the QA checklist and write a `verification.json` for every TSA.

## 9. TSA 29 dead-partition shelf-life lesson

TSA 29 exposed a failure mode that the TSA 23 workflow did not: the dead
partition is not a free volume pool. Check it before promising a 10-year dead
rate.

### What to check

1. **DPKG shelf life.** Read the data package's dead-volume shelf-life table.
   TSA 29 Table 38 gives 50% merchantable at 15 years post-MPB for
   SBPS/SBS/MS/IDF, 25% for ICH/ESSF, and 0% at 25 years (2030). Apply the
   factor by BEC zone; do not use the raw VRI dead volume.
2. **THLB scaling.** Dead volume is reported per block. Multiply by
   `THLB_HA / AREA_HA`; dead on the non-THLB portion is not harvestable.
3. **Live co-production.** Dead-rich blocks also carry merchantable live.
   Sort by shelf-adjusted dead per THLB live and accumulate to the live
   partition. In TSA 29 the 10-year 15M m³ live cap limits dead recovery to
   2.98M m³, not the 6.20M m³ shelf-adjusted total and far below the 14.375M
   m³ target.
4. **Pulse vs sustainable rate.** A one-year plan can pick the highest
   dead/live blocks and meet a large dead target. That is a pulse, not a
   10-year rate. Report both.

### TSA 29 numbers

| Item | Value |
|---|---:|
| VRI dead | 25.80M m³ |
| Shelf-adjusted THLB dead | 6.20M m³ |
| Live-coupled 10-year maximum | 2.98M m³ |
| Sustainable annual dead | 297,900 m³/yr |
| One-year plan | 1.4375M m³ (pulse) |
| 10-year plan | 2.975M m³ (99.9% of coupled max) |

### Recipe addition

Add this after step 4 of the recipe:

> 4b. Build the dead shelf-life model before the 10-year partition: apply the
> DPKG BEC-zone factors, scale to THLB, and compute the live co-production
> frontier. Use the coupled maximum as the dead demand ceiling.
>
> 4c. Build a constraint register before claiming constraint compliance.
> Separate embedded THLB netdowns, applied constraints, deferred spatial
> layers, and items the DPKG says need no modelling. Check that local spatial
> payloads are actually present; a git-annex pointer is not data.

### Road graph acceptance

When the route graph has many component bridges, either rebuild the topology
or record a formal `accepted_with_caveat` decision. State the bridge count and
length, that the bridges are straight-line connectors costed as potential
road, and that route costs are indicative. Do not silently treat them as
surveyed bridges.

## 10. Constraint-stack checklist

TSA 29 showed that “porting the constraint stack” is mostly a data-availability
exercise. Build the register first, then apply only what the local payloads
support.

| Group | TSA 29 count | Meaning |
|---|---:|---|
| Embedded in official THLB | 18 | Do not reapply |
| Applied | 6 | In the current build |
| Deferred spatial | 9 | Rule documented, payload missing |
| Deferred aspatial | 2 | NRL, species/grade split |
| Not modelled per DPKG | 5 | Data package says no modelling required |

Deferred TSA 29 layers: WTR, scenic VQO, lakeshore B–E, mature+old seral,
moose, grizzly, grassland, FSW/ECA, and Dasiqox. The local CCLUP/BCGW layers
are git-annex pointers with missing target objects. Record that as a deferral,
not as compliance. The non-pine 880,000 m³/yr maximum was checked post hoc: the 10-year plan averages 633,649 m³/yr and peaks at 708,880 m³/yr, below the cap. Also deferred: the 115,372 m³/yr non-recoverable loss and the species/grade product split.

### 10-year WS4 check

WS4 dead volume is a static `feature.DeadVolume`; the dead product curve has no
calendar-time dimension. A 10-year WS4 run cannot enforce the DPKG shelf-life
decline. Use the FHOPS tactical-operational model for the 10-year dead
partition, and record the WS4 skip formally with the schema evidence.

## 11. TSA 30 — Fraser (Coast)

TSA 30 is built through a 10-year tactical live plan. The adopted assumptions
are option A mills (`BC-SAW-23`, `BC-SAW-695`, `BC-SAW-1703`, `BC-SAW-363`,
`BC-SAW-488`), 100% live, and a 10-year first period. The full record is in
`docs/TSA30_SETUP.md` and `runtime/industrial/tsa30_setup/verification.json`.

| KPI | Value |
|---|---:|
| AAC | 1,220,808 m³/yr |
| THLB | 250,405 ha |
| Candidate pool | 8,000 blocks, 23.76M m³ |
| Route | 772 component bridges / 237.3 km; 5,840 km spurs; 5 mills |
| 10-year live production | 12,208,080 m³ |
| Objective | 317,546,034 CAD |
| Termination | optimal |
| Solve / build | 6.0 s / 43.7 s |

The TSA 30 constraint register has 14 embedded THLB netdowns, 5 applied
constraints, 8 deferred spatial layers (VQO, IRM, watershed, spotted owl,
winter range, old-seral, WTR, riparian/ESA), 2 deferred aspatial constraints
(NRL, variable retention), and 1 not-modelled item (second-growth priority).

Do not copy the Cariboo constraint stack (WTR/VQO/lakeshore/seral) into
TSA 30. The Fraser DPKG has its own Coastal values: rVQC R 3%, PRL 15%,
PRM 10%, PRH 6%, M 20%; community watershed 5%; NRL 18,425 m³/yr.

## 12. TSA 31 — Soo (Coast)

TSA 31 is built through a 10-year tactical live plan with a documented
helicopter-partition proxy. The adopted assumptions are option A local mills
(`BC-SAW-718`, `BC-PAP-589`, `BC-PLY-24`, `BC-SAW-992`), 100% live, and a
10-year first period. The full record is in `docs/TSA31_SETUP.md` and
`runtime/industrial/tsa31_setup/verification.json`.

| KPI | Value |
|---|---:|
| AAC | 368,276 m³/yr |
| THLB | 93,144 ha |
| Candidate pool | 3,491 blocks, 24.21M m³ |
| Helicopter proxy | 17.9% / 65,900 m³/yr; 789 blocks, 4.336M m³ |
| Route | 363 component bridges / 44.5 km; 1,171.7 km spurs; 4 mills |
| 10-year live production | 3,682,760 m³ |
| Ground / helicopter | 3,023,760 / 659,000 m³ |
| Objective | 106,593,961 CAD |
| Termination | optimal |
| Solve / build | 2.1 s / 17.8 s |

The TSA 31 constraint register has 14 embedded THLB netdowns, 6 applied
constraints, 10 deferred spatial layers (VQC, IRM/opening size, watershed,
spotted owl, marbled murrelet, UWR, OGMA, WTR, riparian/ESA, helicopter
operability), 4 deferred aspatial constraints (NRL, deciduous exclusion,
variable retention, pulp/grade split), and 1 not-modelled item (spotted owl
matrix phase-out priority).

The 17.9% helicopter partition is a **volume proxy**, not a spatial
helicopter land base. The operability code `H` layer is not local; replace the
proxy when it is available.

## 13. TSA 38 — Arrowsmith (Coast)

TSA 38 is built through a 10-year tactical live plan with the deciduous NRFL
partition. The adopted assumptions are option A local mills
(`BC-SAW-1276`, `BC-SAW-1708`, `BC-SAW-1064` for conifer; `BC-PAP-938` for
deciduous/pulp), no live/dead partition, and a 10-year first period. The full
record is in `docs/TSA38_SETUP.md` and
`runtime/industrial/tsa38_setup/verification.json`.

| KPI | Value |
|---|---:|
| AAC | 272,911 m³/yr |
| THLB | 54,444 ha |
| Deciduous NRFL | 6,300 m³/yr |
| Conifer remainder | 266,611 m³/yr |
| Candidate pool | 13,948 blocks, 5.127M m³ |
| Route | 1,298 component bridges / 276.6 km; 4,296 km spurs; 4 mills |
| 10-year live production | 2,729,110 m³ |
| Conifer / deciduous | 2,666,110 / 63,000 m³ |
| Objective | 80,396,493 CAD |
| Termination | optimal |
| Solve / build | 8.7 s / 243.9 s |

The TSA 38 constraint register has 12 embedded THLB netdowns, 6 applied
constraints, 10 deferred spatial layers (VQO, adjacency, community
interface, watershed, spotted owl/murrelet, UWR, OGMA/old-seral, WTR,
riparian/ESA, Clayoquot/east-west/Gulf Islands), 3 deferred aspatial
constraints (NRL, variable retention, root disease), and 1 not-modelled item
(east/west reporting split).

## 14. TSA 39 — Sunshine Coast (Coast)

TSA 39 is built through a 10-year tactical plan with the deciduous partition.
The adopted assumptions are option A mills (Harmac `BC-SAW-488` plus five
small local mills), no live/dead partition, and a 10-year first period. The
full record is in `docs/TSA39_SETUP.md` and
`runtime/industrial/tsa39_setup/verification.json`.

| KPI | Value |
|---|---:|
| AAC | 1,050,000 m³/yr |
| THLB | 222,894 ha |
| Deciduous partition | 85,900 m³/yr |
| Conifer remainder | 964,100 m³/yr |
| Candidate pool | 3,633 blocks, 26.77M m³ |
| Route | 792 component bridges / 389.3 km; 2,654 km spurs; 6 mills + partition |
| 10-year live production | 10,500,000 m³ |
| Conifer / deciduous | 9,641,000 / 859,000 m³ |
| Objective | 311,068,066 CAD |
| Termination | optimal |
| Solve / build | 2.4 s / 16.9 s |

The TSA 39 constraint register has 12 embedded THLB netdowns, 6 applied
constraints, 9 deferred spatial layers (VQO, patch size/adjacency, community
watershed/interface, old-seral/OGMA, WTR, riparian/ESA, wildlife/UWR,
helicopter operability), 2 deferred aspatial constraints (NRL, partial-cutting
retention), and 1 not-modelled item (harvest profile priorities).

## 15. TSA 40 — Fort St. John (North)

TSA 40 is built through a 10-year tactical plan with conifer/deciduous
partitions. The adopted assumptions are option A mills (`BC-SAW-1171`,
`BC-OSB-382`, `BC-SAW-383`, `BC-SAW-609`), no live/dead partition, and a
10-year first period. The full record is in `docs/TSA40_SETUP.md` and
`runtime/industrial/tsa40_setup/verification.json`.

| KPI | Value |
|---|---:|
| AAC | 2,115,000 m³/yr |
| THLB | 1,020,817 ha |
| Conifer / deciduous | 1,200,000 / 915,000 m³/yr |
| Candidate pool | 15,421 blocks, 55.95M m³ |
| Route | 5,460 component bridges / 2,879 km; 12,491 km spurs; 4 mills + partition |
| 10-year live production | 21,150,000 m³ |
| Conifer / deciduous | 12,000,000 / 9,150,000 m³ |
| Objective | 737,471,901 CAD |
| Termination | optimal |
| Solve / build | 9.1 s / 298.9 s |

The TSA 40 constraint register has 13 embedded THLB netdowns, 5 applied
constraints, 7 deferred spatial layers (VQO, seral/early patch, WTP,
riparian/ESA, caribou/UWR/WHA, OGMA, wildlife habitat), 3 deferred aspatial
constraints (NRL, incidental deciduous, variable retention), and 1
not-modelled item (cutblock adjacency).

**Route flag:** 5,460 component bridges / 2,879 km is a major fragmentation
artifact. Rebuild the TSA 40 road graph before operational use.

## 16. TSA 41 — Dawson Creek (North)

TSA 41 is built through a 10-year tactical plan with small-pine and deciduous
partitions. The adopted assumptions are option A mills (`BC-SAW-383`,
`BC-SAW-609`, `BC-SAW-1171`, `BC-OSB-382`), no live/dead partition, and a
10-year first period. The full record is in `docs/TSA41_SETUP.md` and
`runtime/industrial/tsa41_setup/verification.json`.

| KPI | Value |
|---|---:|
| AAC | 1,791,846 m³/yr |
| THLB | 758,335 ha |
| Small pine / deciduous / conifer | 100,000 / 825,200 / 866,646 m³/yr |
| Candidate pool | 7,011 blocks, 106.78M m³ |
| Route | 2,003 component bridges / 733.8 km; 4,419 km spurs; 4 mills + partition |
| 10-year live production | 17,918,460 m³ |
| Conifer / deciduous / small pine | 8,666,460 / 8,252,000 / 1,000,000 m³ |
| Objective | 401,982,012 CAD |
| Termination | optimal |
| Solve / build | 4.4 s / 94.5 s |

The TSA 41 constraint register has 13 embedded THLB netdowns, 5 applied
constraints, 8 deferred spatial layers (VQO, IRM adjacency, UWR, grizzly,
old forest/OGMA, WTP, riparian/ESA, wildlife habitat), 3 deferred aspatial
constraints (NRL, 70% pine profile, mixed-wood retention), and 1 not-modelled
item (MPB dead-potential grade recovery).

## 17. TSA 43 — Nass (North)

TSA 43 is built through a 10-year tactical accessible-conifer plan. The
adopted assumptions are option A mills (`BC-SAW-1437`, `BC-SAW-987`), no
live/dead partition, deciduous-leading stands excluded, and a 10-year first
period. The full record is in `docs/TSA43_SETUP.md` and
`runtime/industrial/tsa43_setup/verification.json`.

| KPI | Value |
|---|---:|
| Total AAC | 865,000 m³/yr |
| Upper Nass partition | 200,000 m³/yr deferred (no road access) |
| Accessible plan | 665,000 m³/yr |
| THLB | 189,174 ha |
| Candidate pool | 1,676 blocks, 33.08M m³ |
| Route | 108 component bridges / 23.7 km; 2,023 km spurs; 2 mills |
| 10-year live production | 6,650,000 m³ |
| Objective | 222,129,595 CAD |
| Termination | optimal |
| Solve / build | 0.84 s / 1.27 s |

The TSA 43 constraint register has 16 embedded THLB netdowns, 6 applied
constraints, 9 deferred spatial layers (Upper Nass access, VQO, adjacency,
hydrology/ECA, UWR, grizzly, old growth/seral, WTR, riparian/ESA), 3 deferred
aspatial constraints (NRL, mixed deciduous, dead potential), and 1
not-modelled item (pine mushroom habitat).

## 18. TSA 44 — Pacific (Coast)

TSA 44 is built through a 10-year tactical plan with a helicopter partition
proxy. The adopted assumptions are option A mills (`BC-SAW-488`, `BC-SAW-1467`,
`BC-SAW-905`), no live/dead partition, deciduous-leading stands excluded, and
a 10-year first period. The full record is in `docs/TSA44_SETUP.md` and
`runtime/industrial/tsa44_setup/verification.json`.

| KPI | Value |
|---|---:|
| AAC | 845,286 m³/yr |
| Helicopter partition | 58,450 m³/yr |
| Conventional remainder | 786,836 m³/yr |
| THLB | 102,187 ha |
| Candidate pool | 13,064 blocks, 15.49M m³ |
| Route | 323 component bridges / 1,750.7 km; 4,619.7 km spurs; 3 mills + partition |
| 10-year live production | 8,452,860 m³ |
| Conventional / helicopter | 7,868,360 / 584,500 m³ |
| Objective | 433,247,734 CAD |
| Termination | optimal |
| Solve / build | 8.5 s / 212.2 s |

The TSA 44 constraint register has 16 embedded THLB netdowns, 5 applied
constraints, 10 deferred spatial layers (Clayoquot, EBM, VQO, adjacency,
hydrology, UWR/murrelet/grizzly, old growth/seral, WTR, riparian/ESA,
helicopter operability), 2 deferred aspatial constraints (NRL, high-retention
yield reduction), and 1 not-modelled item (cultural cedar).

**Route flag:** 323 component bridges / 1,750.7 km, with a 121 km maximum.
The source network already contains 51 km and 37 km connector bridges; the
route graph is not production-grade.

## 19. TSA 45 — Cascadia (South)

TSA 45 is built through a 10-year tactical conifer plan. The adopted
assumptions are the aggregate AAC 346,920 m³/yr, four local mills
(`BC-SAW-810`, `BC-SAW-697`, `BC-SAW-506`, `BC-SAW-1009`), dead-potential
exclusion, and a 10-year first period. The full record is in
`docs/TSA45_SETUP.md` and `runtime/industrial/tsa45_setup/verification.json`.

| KPI | Value |
|---|---:|
| AAC | 346,920 m³/yr |
| THLB | 86,258 ha |
| Candidate pool | 2,796 blocks, 14.85M m³ |
| Route | 182 component bridges / 158.5 km; 955.7 km spurs; 4 mills |
| 10-year live production | 3,469,200 m³ |
| Objective | 216,352,323 CAD |
| Termination | optimal |
| Solve / build | 1.55 s / 5.4 s |

The TSA 45 constraint register has 13 embedded THLB netdowns, 6 applied
constraints, 7 deferred spatial layers (business-area partitions, OGMA/seral,
VQO, adjacency, riparian/WTR, UWR/wildlife, community watersheds), 2 deferred
aspatial constraints (unsalvaged losses, variable retention), and 1
not-modelled item (business-area spatial partition enforcement).

The 2020 AAC rationale was obtained and saved as
`data/tsr_reference/tsa-45/45tsra_2020.pdf`; it partitions the original
356,230 m³/yr across TKO/TOC/TCC/TSK, scaled to the current 346,920 m³/yr.

## 20. TSA 46 — GBR North (superseded)

This early blocked record is **superseded by section 46**. The full VRI
fragment geometry was recovered from the FEMIC public runtime, the spatial
VRI/FEMIC THLB pattern was calibrated to the AAC/MAI target, the official FAIB
GDB totals were re-read across all active vintages, and a screening 10-year
tactical plan was built. See section 46 and `docs/TSA46_SETUP.md` for
the current record.

## 21. TSA 48 — North Island (Coast)

TSA 48 is built through a 10-year tactical sawlog plan. The adopted assumptions
are the current AAC 1,096,000 m³/yr, four mills (`BC-SAW-488`, `BC-SAW-1153`,
`BC-SAW-711`, `BC-SAW-1706`), no live/dead partition, and a 10-year first
period. The full record is in `docs/TSA48_SETUP.md` and
`runtime/industrial/tsa48_setup/verification.json`.

| KPI | Value |
|---|---:|
| AAC | 1,096,000 m³/yr |
| THLB | 172,388 ha |
| Candidate pool | 20,000 blocks, 15.58M m³ |
| Route | 3,001 component bridges / 368.0 km; 3,823.5 km spurs; 4 mills |
| 10-year live production | 10,960,000 m³ |
| Objective | 552,383,305 CAD |
| Termination | optimal |
| Solve / build | 14.7 s / 275.5 s |

The TSA 48 constraint register has 13 embedded THLB netdowns, 5 applied
constraints, 8 deferred spatial layers (OGMA/seral, VQO, adjacency,
community/FSW watersheds, UWR/elk, WTR, riparian/ESA, WHA), 3 deferred
aspatial constraints (NRL, dead potential, deciduous demand), and 1
not-modelled item (district harvest-flow split).

## 22. TSA 01 — Arrow (South)

TSA 01 is built through a 10-year tactical sawlog plan. The adopted
assumptions are AAC 500,000 m³/yr, three local mills (`BC-SAW-1383`,
`BC-SAW-920`, `BC-PAP-957`), no live/dead partition, and a 10-year first
period. The 2016 data package and 2017 AAC rationale were obtained and saved
under `data/tsr_reference/tsa-01/`. The full record is in
`docs/TSA01_SETUP.md` and `runtime/industrial/tsa01_setup/verification.json`.

| KPI | Value |
|---|---:|
| AAC | 500,000 m³/yr |
| THLB | 186,466 ha |
| Candidate pool | 10,416 blocks, 51.78M m³ |
| Route | 482 component bridges / 156.9 km; 3,579.1 km spurs; 3 mills |
| 10-year live production | 5,000,000 m³ |
| Objective | 102,795,541 CAD |
| Termination | optimal |
| Solve / build | 5.9 s / 75.9 s |

The TSA 01 constraint register has 14 embedded THLB netdowns, 5 applied
constraints, 7 deferred spatial layers (adjacency, watersheds, VQO,
old/mature seral, UWR/caribou/grizzly, WTP, riparian/ESA), 3 deferred aspatial
constraints (NRL, dead potential, mixed deciduous), and 1 not-modelled item
(steep-slope partition not established).

## 23. TSA 02 — Boundary (South)

TSA 02 is built through a 10-year tactical sawlog plan. The adopted
assumptions are AAC 619,746 m³/yr, three local mills (`BC-SAW-1383`,
`BC-SAW-1287`, `BC-PAP-679`), no live/dead partition, and a 10-year first
period. The 2011 data package is local. The full record is in
`docs/TSA02_SETUP.md` and `runtime/industrial/tsa02_setup/verification.json`.

| KPI | Value |
|---|---:|
| AAC | 619,746 m³/yr |
| THLB | 272,286 ha |
| Candidate pool | 18,056 blocks, 31.44M m³ |
| Route | 626 component bridges / 114.8 km; 10,719.8 km spurs; 3 mills |
| 10-year live production | 6,197,460 m³ |
| Objective | 153,685,800 CAD |
| Termination | optimal |
| Solve / build | 11.6 s / 220.8 s |

The TSA 02 constraint register has 14 embedded THLB netdowns, 5 applied
constraints, 7 deferred spatial layers (adjacency, community watersheds, VQO,
old/mature seral, UWR/grizzly, WTP, riparian/ESA), 3 deferred aspatial
constraints (NRL, dead potential, mixed deciduous), and 1 not-modelled item
(grizzly bear GWM).

## 24. TSA 03 — Bulkley (North)

TSA 03 is built through a 10-year tactical sawlog plan at the **current
FNWL-adjusted AAC of 833,268 m³/yr** effective 2025-06-18. The 2014
determination was 852,000 m³/yr; the FNWL N2M adjustment removed 18,732 m³/yr.
The adopted mills are `BC-SAW-352`, `BC-SAW-680` and `BC-SAW-384`, with no
live/dead partition and a 10-year first period. The 2011 data package and the
January 2014 rationale are local. The full record is in
`docs/TSA03_SETUP.md` and `runtime/industrial/tsa03_setup/verification.json`.

| KPI | Value |
|---|---:|
| AAC | 833,268 m³/yr |
| 2014 determination | 852,000 m³/yr |
| FNWL N2M adjustment | −18,732 m³/yr |
| THLB | 283,510 ha |
| Candidate pool | 10,000 blocks, 14.15M m³ |
| Route | 392 component bridges / 140.4 km; 5,962.2 km spurs; 3 mills |
| 10-year live production | 8,332,680 m³ |
| Objective | 207,570,335 CAD |
| Termination | optimal |
| Solve / build | 5.8 s / 76.5 s |

The AAC reconciliation is documented in
`data/tsr_reference/tsa-03/bulkley_2025_fnwl_adjustment.txt`. The 200-year
base-case profile (802,470 / 752,400 / 881,290 m³/yr) is the 2014 determination
profile and is not the current AAC.

The TSA 03 constraint register has 13 embedded THLB netdowns, 5 applied
constraints, 7 deferred spatial layers (M/P partition, VQO, seral/patch size,
riparian/WTR, watersheds, wildlife, OGMA), 3 deferred aspatial constraints
(NRL, dead potential/MPB shelf life, deciduous), and 1 not-modelled item
(community forest AAC).

**Key caveat:** the 41% marginal sawlog/pulp partition is **not enforced**
because no per-block stand-quality attribute is available. The plan meets the
aggregate AAC only.

## 25. TSA 04 — Cassiar (North)

TSA 04 is built through a 10-year tactical sawlog plan for the current
119,791 m³/yr Iskut-block AAC. The adopted assumptions are two mills
(`BC-SAW-1437`, `BC-SAW-987`), no live/dead partition, and a 10-year first
period. The 2013 data package is local. The full record is in
`docs/TSA04_SETUP.md` and `runtime/industrial/tsa04_setup/verification.json`.

| KPI | Value |
|---|---:|
| Current AAC | 119,791 m³/yr |
| 2002 TSA AAC | 305,000 m³/yr |
| THLB | 207,581 ha |
| Candidate pool | 2,394 blocks, 15.29M m³ |
| Route | 115 component bridges / 57.1 km; 7,575.2 km spurs; 2 mills |
| 10-year live production | 1,197,910 m³ |
| Objective | 68,666,874 CAD |
| Termination | optimal |
| Solve / build | 1.1 s / 3.7 s |

The TSA 04 constraint register has 13 embedded THLB netdowns, 5 applied
constraints, 7 deferred spatial layers (supply-block partitions, pulp
priority, VQO, seral, patch size, watersheds/grizzly, riparian/WTR/OGMA), 3
deferred aspatial constraints (NRL, dead potential, deciduous), and 1
not-modelled item (sawlog/pulp harvest priority).

**Key caveat:** only the Iskut-block AAC is modelled. Dease-Liard and Atlin
are deferred because supply-block membership is not local.

## 26. TSA 05 — Cranbrook (South)

TSA 05 is built through a 10-year tactical sawlog plan. The adopted
assumptions are AAC 808,000 m³/yr, three local mills (`BC-SAW-132`,
`BC-SAW-1288`, `BC-SAW-456`), no live/dead partition, and a 10-year first
period. The 2016 data package is local. The full record is in
`docs/TSA05_SETUP.md` and `runtime/industrial/tsa05_setup/verification.json`.

| KPI | Value |
|---|---:|
| AAC | 808,000 m³/yr |
| THLB | 351,765 ha |
| Candidate pool | 10,000 blocks, 9.07M m³ |
| Route | 696 component bridges / 125.6 km; 3,882.8 km spurs; 3 mills |
| 10-year live production | 8,080,000 m³ |
| Objective | 216,872,570 CAD |
| Termination | optimal |
| Solve / build | 5.3 s / 69.0 s |

The TSA 05 constraint register has 13 embedded THLB netdowns, 5 applied
constraints, 6 deferred spatial layers (marginal partition, VQO, seral, patch
size, watersheds/grizzly, riparian/WTR/OGMA), and 3 deferred aspatial
constraints (NRL, dead potential, deciduous).

**Key caveat:** the 33,000 m³/yr marginal-stand partition is **not enforced**
because no PFT/stand-quality attribute is available per block.

## 27. TSA 07 — Golden (South)

TSA 07 is built through a 10-year tactical sawlog plan. The adopted
assumptions are AAC 485,000 m³/yr, three local mills (`BC-PLY-1690`,
`BC-SAW-1704`, `BC-SAW-163`), no live/dead partition, and a 10-year first
period. The 2008 data package and 2010 AAC rationale were obtained and saved.
The full record is in `docs/TSA07_SETUP.md` and
`runtime/industrial/tsa07_setup/verification.json`.

| KPI | Value |
|---|---:|
| AAC | 485,000 m³/yr |
| THLB | 141,530 ha |
| Candidate pool | 13,973 blocks, 23.15M m³ |
| Route | 229 component bridges / 51.8 km; 10,598.5 km spurs; 3 mills |
| 10-year live production | 4,850,000 m³ |
| Objective | 109,018,620 CAD |
| Termination | optimal |
| Solve / build | 8.3 s / 132.3 s |

The TSA 07 constraint register has 14 embedded THLB netdowns, 5 applied
constraints, 6 deferred spatial layers (VQO, green-up/adjacency, old/mature
seral, caribou, riparian/WTR, UWR), and 3 deferred aspatial constraints (NRL,
dead potential, deciduous).

## 28. TSA 08 — Fort Nelson (North)

TSA 08 is built through a 10-year tactical sawlog plan. The adopted
assumptions are AAC 2,582,350 m³/yr, three mills (`BC-SAW-1171`,
`BC-SAW-383`, `BC-SAW-609`), no partitions, no live/dead partition, and a
10-year first period. The February 2017 data package is local and was used for
the constraint register; the 2019 AAC rationale was not in the document index.
The full record is in `docs/TSA08_SETUP.md` and
`runtime/industrial/tsa08_setup/verification.json`.

| KPI | Value |
|---|---:|
| AAC | 2,582,350 m³/yr |
| THLB | 1,432,269 ha |
| Candidate pool | 15,000 blocks, 26.44M m³ |
| Route | 480 component bridges / 291.0 km; 24,079.4 km spurs; 3 mills |
| 10-year live production | 25,823,500 m³ |
| Objective | 1,893,849,543 CAD |
| Termination | optimal |
| Solve / build | 9.9 s / 158.4 s |

The TSA 08 constraint register has 19 embedded THLB netdowns, 5 applied
constraints, 6 deferred spatial layers (VQO, adjacency/green-up, old-forest
retention, caribou WHA/UWR, riparian/WTR, western operability), 3 deferred
aspatial constraints (NRL, deciduous/conifer separation, dead potential), and
1 not-modelled item (patch size).

**Key caveat:** the official THLB layer is **partial (44% coverage)**; the
remainder is VRI-derived. No Fort Nelson sawmill is in the facility list, so
the plan hauls 402–435 km to Fort St. John/Chetwynd; transport is 77% of the
objective and reflects straight-line connectors, not surveyed roads.

## 29. TSA 09 — Invermere (South)

TSA 09 is built through a 10-year tactical sawlog plan. The adopted
assumptions are AAC 424,800 m³/yr (from 2022-06-30), three mills
(`BC-SAW-141`, `BC-SAW-132`, `BC-SAW-456`), no AAC partitions, no live/dead
partition, and a 10-year first period. The October 2015 data package and June
2017 AAC rationale are local. The full record is in `docs/TSA09_SETUP.md` and
`runtime/industrial/tsa09_setup/verification.json`.

| KPI | Value |
|---|---:|
| AAC | 424,800 m³/yr |
| THLB | 195,614 ha |
| Candidate pool | 12,689 blocks, 23.66M m³ |
| Route | 613 component bridges / 69.8 km; 7,162.9 km spurs; 3 mills |
| 10-year live production | 4,248,000 m³ |
| Objective | 108,972,888 CAD |
| Termination | optimal |
| Solve / build | 7.2 s / 111.8 s |

The TSA 09 constraint register has 17 embedded THLB netdowns, 5 applied
constraints, 7 deferred spatial layers (VQO, green-up/adjacency, mature/old
seral, UWR U-4-006, community watersheds, steep-slope distribution,
riparian/WTR/WHA), 2 deferred aspatial constraints (NRL, dead potential), and
5 not-modelled items (harvest priority sequence, PFT priority, FMER priority,
patch size, grizzly habitat).

**Key caveat:** 2,333 of the 15,022 scheduled blocks have zero live volume at
current age and are excluded from the tactical pool. The AAC already accounts
for a 4.8% PFT overestimate and a 5.8% dead-potential underestimate.

## 30. TSA 10 — Kalum (North)

TSA 10 in the bundle is **Kalum**, not Arrow Lakes. It is built through a
10-year tactical sawlog plan. The adopted assumptions are AAC 329,024 m³/yr
(2011 TSR AAC 424,000 less a 94,976 m³/yr 2018 Part 13 reduction for the
Kitsumkalum-Kitselas Designated Area No. 1), three mills (`BC-SAW-987`,
`BC-SAW-1437`, `BC-SAW-1736`), no AAC partitions, no live/dead partition, and
a 10-year first period. The 2009 data package, 2011 AAC rationale, 2018 Part 13
rationale, and 2023 order are local. The full record is in
`docs/TSA10_SETUP.md` and `runtime/industrial/tsa10_setup/verification.json`.

| KPI | Value |
|---|---:|
| AAC | 329,024 m³/yr |
| THLB | 80,820 ha |
| Candidate pool | 5,887 blocks, 27.56M m³ |
| Route | 289 component bridges / 102.3 km; 3,535.9 km spurs; 3 mills |
| 10-year live production | 3,290,240 m³ |
| Objective | 76,472,302 CAD |
| Termination | optimal |
| Solve / build | 3.2 s / 25.0 s |

The TSA 10 constraint register has 13 embedded THLB netdowns, 5 applied
constraints, 7 deferred spatial layers (VQO, patch size/adjacency, community
watersheds, grizzly mid-seral, seral distribution, designated area,
riparian/WTR/UWR/WHA), 2 deferred aspatial constraints (NRL, dead potential),
and 3 not-modelled items (sawlog/pulplog partition, harvest sequence, proposed
grizzly WHAs).

**Key caveats:** the Kitsumkalum-Kitselas designated-area boundary is not
local, so spatial exclusion cannot be verified; the maximum component bridge is
14.14 km. Fleet capacity was set to the AAC (not AAC × 1.05) to eliminate mill
inventory carryover and force the exact annual harvest.

## 31. TSA 11 — Kamloops (South)

TSA 11 in the bundle is **Kamloops**, not Okanagan. It is built through a
10-year tactical plan with the 200,000 m³/yr cedar/hemlock partition enforced.
The adopted assumptions are AAC 2,100,000 m³/yr (2,300,000 for 2016-2021),
five mills (`BC-SAW-979`, `BC-SAW-167`, `BC-SAW-66`, `BC-SAW-551`,
`BC-PAP-963`), and a 10-year first period. The September 2014 data package and
May 2016 AAC rationale are local. The full record is in `docs/TSA11_SETUP.md`
and `runtime/industrial/tsa11_setup/verification.json`.

| KPI | Value |
|---|---:|
| AAC | 2,100,000 m³/yr |
| Cedar/hemlock partition | 200,000 m³/yr (enforced) |
| THLB | 931,373 ha |
| Candidate pool | 20,000 blocks, 49.84M m³ |
| Route | 1,543 component bridges / 303.9 km; 5,559.4 km spurs; 5 mills |
| 10-year production | 21,000,000 m³ (19M sawlog + 2M C/H) |
| Objective | 496,888,190 CAD |
| Termination | optimal |
| Solve / build | 19.2 s / 545.1 s |

The TSA 11 constraint register has 13 embedded THLB netdowns, 6 applied
constraints, 7 deferred spatial layers (VQO, adjacency/patch size, community
watersheds, mule deer UWR, caribou modified/corridor, FSW,
riparian/WTR/WHA), 2 deferred aspatial constraints (NRL, dead pine/grade 4),
and 3 not-modelled items (deciduous partition, natural disturbance outside the
THLB, draft mule deer GAR order).

**Key caveats:** the facility list has no Kamloops sawmills, so `BC-PAP-963`
takes 984,783 m³/yr (47% of the AAC). The partition is apportioned to NRFLs and
BCTS, not to a specific mill; assigning it to `BC-SAW-167` is a modelling
assumption. The no-partition sensitivity harvests only 10,974 m³/yr from
CW/HW-leading stands older than 140 years.

## 32. TSA 12 — Kispiox (North)

TSA 12 in the bundle is **Kispiox**, not Revelstoke. It is built through a
10-year tactical sawlog plan. The adopted assumptions are AAC 496,000 m³/yr from
2026-07-02 (no partitions; the 2008 remote-area 177,000 m³/yr partition was not
continued), three mills (`BC-SAW-1437`, `BC-SAW-352`, `BC-SAW-680`), and a
10-year first period. The July 2026 AAC rationale is authoritative; the 2007
data package provides historical layer detail. The full record is in
`docs/TSA12_SETUP.md` and `runtime/industrial/tsa12_setup/verification.json`.

| KPI | Value |
|---|---:|
| AAC | 496,000 m³/yr |
| THLB | 265,619 ha |
| Candidate pool | 7,311 blocks, 105.22M m³ |
| Route | 128 component bridges / 26.4 km; 9,897.8 km spurs; 3 mills |
| 10-year live production | 4,960,000 m³ |
| Objective | 135,815,157 CAD |
| Termination | optimal |
| Solve / build | 4.5 s / 36.3 s |

The TSA 12 constraint register has 15 embedded THLB netdowns, 5 applied
constraints, 8 deferred spatial layers (TAP old-growth deferrals, moose UWR,
grizzly road density/seral, hydrological ECA, VQO/patch size/ecosystem networks,
OGMA/riparian/WTR verification, cedar management, cultural heritage), 4 deferred
aspatial constraints (dead potential, inventory yield, WBB, remote-area harvest
scheduling), and 4 not-modelled items (AAC partitions, deciduous, listed
species, pine mushroom habitat).

**Key caveats:** the official 2007/2009 THLB layer covers only 49% of the AFLB
and is 35.9% above the 2026 THLB; the instance is calibrated to 265,619 ha.
TAP old-growth deferral areas (21,103 ha) are not excluded, and moose UWR 6-040
was not in the base case. Cedar harvest (33,500 m³/yr) is above the sustainable
level (~15,000 m³/yr) and no cedar partition is applied.

## 33. TSA 13 — Kootenay Lake (South)

TSA 13 in the bundle is **Kootenay Lake**, not Boundary. It is built through a
10-year tactical plan with the old/non-old forest partition enforced. The
adopted assumptions are AAC 550,000 m³/yr from 2024-06-04 (25,300 m³/yr old
maximum + 524,700 m³/yr non-old maximum), four mills (`BC-SAW-1288`,
`BC-SAW-940`, `BC-SAW-904`, `BC-SAW-915`), and a 10-year first period. The June
2024 AAC rationale and November 2020 data package are local. The full record is
in `docs/TSA13_SETUP.md` and `runtime/industrial/tsa13_setup/verification.json`.

| KPI | Value |
|---|---:|
| AAC | 550,000 m³/yr |
| Old / non-old partition | 25,300 / 524,700 m³/yr |
| THLB | 168,501 ha |
| Candidate pool | 20,000 blocks, 12.54M m³ |
| Route | 371 component bridges / 76.5 km; 3,903.0 km spurs; 4 mills |
| 10-year production | 5,500,000 m³ (253,000 old + 5,247,000 non-old) |
| Objective | 138,640,762 CAD |
| Termination | optimal |
| Solve / build | 13.5 s / 537.7 s |

The TSA 13 constraint register has 12 embedded THLB netdowns, 6 applied
constraints, 9 deferred spatial layers (TAP old-growth deferrals, grizzly
habitat/road density, caribou draft core/matrix, community watersheds, domestic
watersheds, VQO/UWR, OGMA/riparian/WTR verification, Qat'muk IPCA, goshawk
habitat), 7 deferred aspatial constraints (landings, additional WTR, steep
slopes, SDM, archaeological sites, climate change, managed-stand yield), and 4
not-modelled items (partial harvesting, carbon, recreation/Dewdney trail,
domestic-watershed cap).

**Key caveats:** NDT is not in the compiled dataset, so the old partition uses a
conservative age >140 proxy instead of the legal >250 (NDT 1/2/4) / >140 (NDT 3)
thresholds. TAP old-growth deferral areas (6,404 ha THLB) are not excluded. The
no-partition sensitivity harvests about 242,509 m³/yr from stands older than 140
years, 9.6× the old-forest maximum.

## 34. TSA 14 — Lakes (North)

TSA 14 in the bundle is **Lakes**, not Merritt. It is built through a 10-year
**live** tactical plan. The AAC is 970,000 m³/yr with live conifer (max
400,000), live deciduous (max 20,000) and dead (max 550,000) partitions; the
compiled dataset is live-only, so the plan enforces 400,000 m³/yr conifer +
20,000 m³/yr deciduous and **defers the 550,000 m³/yr dead partition**. The
adopted mills are `BC-SAW-1014`, `BC-SAW-1377` and `BC-SAW-1731` (all Burns
Lake). The November 2019 rationale and June 2018 data package are local. The
full record is in `docs/TSA14_SETUP.md` and
`runtime/industrial/tsa14_setup/verification.json`.

| KPI | Value |
|---|---:|
| AAC | 970,000 m³/yr (live plan 420,000) |
| THLB | 363,194 ha |
| Candidate pool | 20,000 blocks, 10.03M m³ |
| Route | 714 component bridges / 150.3 km; 8,717.8 km spurs; 3 mills |
| 10-year live production | 4,200,000 m³ (4.0M conifer + 0.2M deciduous) |
| Objective | 110,316,962 CAD |
| Termination | optimal |
| Solve / build | 14.0 s / 515.7 s |

The TSA 14 constraint register has 12 embedded THLB netdowns, 6 applied
constraints, 7 deferred spatial layers (dead-volume partition,
OGMA/riparian/WTR/UWR, seral/caribou, grizzly/moose/deer, VQO, hydrological
ECA, low-live-volume performance), 5 deferred aspatial constraints (dead
potential, deciduous by-catch, fire-impacted dead, settlement/FNWL, grade 4),
and 4 not-modelled items (low-volume partition, partial harvesting,
climate/carbon, watershed constraints).

**Key caveats:** the 550,000 m³/yr dead partition is 57% of the AAC and is not
modelled because the compiled dataset has no dead-volume attribute. The AAC
depends on harvesting low live-volume stands; no low-volume partition is
enforced. The no-partition sensitivity harvests about 62,806 m³/yr from
deciduous-leading stands, 3.1× the 20,000 m³/yr deciduous maximum.

## 35. TSA 15 — Lillooet (South)

TSA 15 in the bundle is **Lillooet** (the previous label said Lillooet South).
It is built through a 10-year **live** tactical plan. The AAC is 375,000 m³/yr,
comprising a 300,000 m³/yr live maximum (with a 180,000 m³/yr live-slope<40%
maximum) and a 75,000 m³/yr dead component. The compiled dataset has neither
dead volume nor slope class, so the plan enforces the 300,000 m³/yr live maximum
and **defers both the dead and slope partitions**. The adopted mills are
`BC-PLY-168` (Lillooet), `BC-PLY-813` (Savona) and `BC-SAW-535` (Merritt). The
October 2023 rationale and January 2021 data package are local. The full record
is in `docs/TSA15_SETUP.md` and `runtime/industrial/tsa15_setup/verification.json`.

| KPI | Value |
|---|---:|
| AAC | 375,000 m³/yr (live plan 300,000) |
| Dead component | 75,000 m³/yr (deferred) |
| Live slope <40% maximum | 180,000 m³/yr (deferred) |
| THLB | 163,040 ha |
| Candidate pool | 27,370 blocks, 22.64M m³ |
| Route | 150 component bridges / 36.8 km; 28,808.5 km spurs; 3 mills |
| 10-year live production | 3,000,000 m³ |
| Objective | 76,478,727 CAD |
| Termination | optimal |
| Solve / build | 21.2 s / 558.1 s |

The TSA 15 constraint register has 12 embedded THLB netdowns, 6 applied
constraints, 8 deferred spatial layers (live-slope partition, dead-volume
partition, TAP old growth, OGMA/WHA, grizzly, UWR/community watersheds,
riparian/WTR, dry sites/low-volume stands), 5 deferred aspatial constraints
(dead potential, cultural heritage, net quantified adjustment,
wildfire/forest health, WUI), and 4 not-modelled items (low-volume partition,
partial cutting, climate, WUI fuel treatments).

**Key caveats:** the 75,000 m³/yr dead component is 20% of the AAC and is not
modelled; the 180,000 m³/yr live-slope<40% maximum is not enforced (it implies
at least 120,000 m³/yr from slopes ≥40%). The 28,809 km spur estimate is very
high, and cultural heritage exclusion (−7%) is not applied.

## 36. TSA 16 — Mackenzie (North)

TSA 16 is **Mackenzie**. It is built through a 10-year tactical plan at the
June 2024 AAC of 2,321,476 m³/yr (the May 2023 AAC was 2.39 million m³/yr,
reduced by 68,524 m³/yr for the Klinse-za / Twin Sisters Park expansion). The
AAC carries a 1.17 million m³/yr southwestern geographic partition; the
boundary is not local, so the plan **defers the partition**. The adopted mills
are `BC-SAW-210` (Mackenzie), `BC-SAW-1472` (Fort St. James), `BC-SAW-383`
(Chetwynd) and `BC-SAW-389` (Prince George). The 2023 rationale, 2024 park
rationale and 2012 data package are local. The full record is in
`docs/TSA16_SETUP.md` and `runtime/industrial/tsa16_setup/verification.json`.

| KPI | Value |
|---|---:|
| AAC | 2,321,476 m³/yr |
| SW partition maximum | 1,170,000 m³/yr (deferred) |
| THLB | 1,500,726 ha (instance) vs 1,228,612 ha (2023 rationale) |
| Candidate pool | 20,000 blocks, 92.03M m³ |
| Route | 1,068 component bridges / 180.1 km; 34,505.3 km spurs; 4 mills |
| 10-year production | 23,214,760 m³ |
| Objective | 818,723,493 CAD |
| Termination | optimal |
| Solve / build | 15.8 s / 271.5 s |

The TSA 16 constraint register has 12 embedded THLB netdowns, 6 applied
constraints, 9 deferred spatial layers (SW partition, TAP old growth,
M-KMA/Ingenika/Chuyaza, caribou/fisher/grizzly, FSW, UWR/VQO/watersheds,
riparian/WTR, cable/mixed operability, aspen), 6 deferred aspatial constraints
(rust, site productivity, net adjustment, genetic worth, climate, harvest
concentration), and 4 not-modelled items (partial harvesting, carbon,
community-watershed ECA, grade 4).

**Key caveats:** the 1.17 million m³/yr southwestern partition is not enforced,
and the cost-minimizing plan is likely to overconcentrate harvest there. The
instance THLB is 22% larger than the 2023 rationale's 1,228,612 ha. The
34,505 km spur estimate is very high.

## 37. TSA 17 — Robson Valley (North)

TSA 17 is **Robson Valley**. It is built through a 10-year tactical plan at the
2021 FNWL N3C-adjusted AAC of 337,574 m³/yr (the 2014 AAC was 400,000 m³/yr
with a 355,000 m³/yr accessible-area partition). The accessibility boundary is
not local, so the plan **defers the partition**; a pro-rata equivalent is about
299,600 m³/yr. The adopted mills are `BC-SAW-754` (Valemount), `BC-SAW-994`
(McBride), `BC-SAW-1253` (Quesnel) and `BC-SAW-1387` (Hixon). The 2014 rationale
and 2012 data package are local; a new TSR is in progress (2025 data package).
The full record is in `docs/TSA17_SETUP.md` and
`runtime/industrial/tsa17_setup/verification.json`.

| KPI | Value |
|---|---:|
| AAC | 337,574 m³/yr |
| Accessible partition | 355,000 m³/yr (2014); ~299,600 pro-rata (deferred) |
| THLB | 132,497 ha |
| Candidate pool | 661 blocks, 34.08M m³ |
| Route | 227 component bridges / 57.2 km; 632.0 km spurs; 4 mills |
| 10-year production | 3,375,740 m³ |
| Objective | 122,616,186 CAD |
| Termination | optimal |
| Solve / build | 0.3 s / 0.2 s |

The TSA 17 constraint register has 13 embedded THLB netdowns, 5 applied
constraints, 7 deferred spatial layers (accessible partition,
OGMA/riparian/WTR/UWR, VQO/watersheds/FSW, aspen, old-growth cedar-hemlock,
grizzly buffers, MPB dead pine), 6 deferred aspatial constraints (stand-level
retention, inventory age, dead potential, aspen, FNWL adjustment, uneconomic
areas), and 4 not-modelled items (partial harvesting, climate,
community-watershed ECA, aspen markets).

**Key caveats:** the accessible-area partition is not enforced. The facility
list lacks a major McBride mill, so 98.6% of the plan hauls to Quesnel/Hixon.
The plan is a coarse 661-block screen, and 60 scheduled blocks have zero live
volume at current age.

## 38. TSA 18 — Merritt (South)

TSA 18 is **Merritt**. It is built through a 10-year tactical plan at the
two-tier AAC: 1,500,000 m³/yr for 2016-2021 and 1,200,000 m³/yr from
2021-03-30, with **no partitions**. The adopted mills are `BC-SAW-535`
(Merritt), `BC-SAW-309` (Princeton) and `BC-SAW-1335` (West Kelowna). The March
2016 rationale and 2009 data package are local. The full record is in
`docs/TSA18_SETUP.md` and `runtime/industrial/tsa18_setup/verification.json`.

| KPI | Value |
|---|---:|
| AAC | 1,200,000 m³/yr (1.5M for 2016-2021) |
| THLB | 592,687 ha |
| Candidate pool | 20,000 blocks, 50.19M m³ |
| Route | 1,313 component bridges / 361.4 km; 9,287.8 km spurs; 3 mills |
| 10-year production | 12,000,000 m³ |
| Objective | 273,455,199 CAD |
| Termination | optimal |
| Solve / build | 12.7 s / 278.0 s |

The TSA 18 constraint register has 14 embedded THLB netdowns, 5 applied
constraints, 9 deferred spatial layers (Stoyoma/XeXe,
OGMA/WHA/UWR/riparian/WTR, VQO, community watersheds, draft FSWs, grizzly WHAs,
low-volume/dry-belt stands, adjacency, MPB dead pine), 7 deferred aspatial
constraints (NRL, WTR error, regenerating stand volume, genetic gain, riparian,
UWR, community-watershed adjustments), and 3 not-modelled items (climate,
cumulative effects, partial harvesting).

**Key caveats:** Stoyoma Mountain (6,969 ha; 1.25% of THLB) is included in the
plan. The AAC depends on low-volume/dry-belt stands and about 200,000 m³/yr from
UWR planning cells, but no such profile is enforced. NRL (47,000 m³/yr, 4%) and
the WTR +30,000 m³/yr correction are embedded in the AAC but not applied.

## 39. TSA 20 — Morice (North)

TSA 20 is **Morice**. It is built through a 10-year tactical plan at the 2025
FNWL N2M-adjusted AAC of 1,395,081 m³/yr (the 2015 determination set 1.9M for
2015-2020 with a 1.6M live maximum, and 1.6M thereafter; no current partitions).
The adopted mills are `BC-SAW-680` (Houston), `BC-SAW-352` (Smithers) and
`BC-SAW-384` (Burns Lake). The 2015 rationale, 2013 data package and 2008 data
package are local. The full record is in `docs/TSA20_SETUP.md` and
`runtime/industrial/tsa20_setup/verification.json`.

| KPI | Value |
|---|---:|
| AAC | 1,395,081 m³/yr |
| THLB | 648,956 ha |
| Candidate pool | 20,000 blocks, 47.78M m³ |
| Route | 829 component bridges / 197.4 km; 10,522.2 km spurs; 3 mills |
| 10-year production | 13,950,810 m³ |
| Objective | 338,120,174 CAD |
| Termination | optimal |
| Solve / build | 12.7 s / 280.7 s |

The TSA 20 constraint register has 12 embedded THLB netdowns, 5 applied
constraints, 9 deferred spatial layers (caribou draft WHA/UWR, grizzly road
density, fisher, VQO, seral/old growth, riparian/WTR, First Nations cultural
areas, MPB dead pine, operability), 5 deferred aspatial constraints (dead
potential, WTR, inventory, FNWL N2M, MPB shelf life), and 4 not-modelled items
(climate, partial harvesting, future forest health, community-watershed ECA).

**Key caveats:** the 2015 rationale is the last full determination; the 2025
FNWL N2M adjustment rationale was not fetched. The base case assumed 67% of the
first-five-year harvest from dead pine-leading stands, but recent harvest was
18% dead pine; dead potential (+5.5%) and WTR (−1% mid / −4% long) are embedded
in the AAC but not applied.

## 40. TSA 22 — Okanagan (South)

TSA 22 is **Okanagan**. It is built through a 10-year tactical plan at the
January 2022 AAC of 2,462,800 m³/yr (20% below the previous 3,078,405 m³/yr and
7% below the 2006 pre-MPB AAC; no partitions). The adopted mills are
`BC-SAW-74` (Coldstream), `BC-SAW-178` (Armstrong), `BC-PLY-1434` (Armstrong)
and `BC-PLY-473` (Lumby). The January 2022 rationale and December 2017 data
package are local. The full record is in `docs/TSA22_SETUP.md` and
`runtime/industrial/tsa22_setup/verification.json`.

| KPI | Value |
|---|---:|
| AAC | 2,462,800 m³/yr |
| THLB | 760,781 ha |
| Candidate pool | 22,989 blocks, 122.92M m³ |
| Route | 2,486 component bridges / 492.2 km; 11,291.8 km spurs; 4 mills |
| 10-year production | 24,628,000 m³ |
| Objective | 555,727,671 CAD |
| Termination | optimal |
| Solve / build | 20.8 s / 399.0 s |

The TSA 22 constraint register has 13 embedded THLB netdowns, 5 applied
constraints, 10 deferred spatial layers (OGMA, WHA/UWR, caribou/grizzly,
community watersheds, Peachland, Birch Creek, cultural heritage, sapsucker,
national park reserve, very dry sites), 6 deferred aspatial constraints (NRL,
roads, root rot, research areas, waste/grade 4, cedar utilization), and 4
not-modelled items (climate, partial harvesting/Syilx standards, range
practices, carbon).

**Key caveats:** the AAC reflects a net overestimation of almost 6% across
community watersheds, cultural heritage, Birch Creek, roads, root rot, research
and the national park reserve; those adjustments are not reapplied to the
tactical plan. The 492 km of component bridges is severe, and OGMA/WHA/UWR/
watersheds/cultural/NPR constraints are deferred.

## 41. TSA 23 — 100 Mile House (South)

TSA 23 is **100 Mile House**. It is built through a 10-year **live** tactical
plan. The AAC is 967,805 m³/yr from 2018-11-07, of which no more than
477,707 m³/yr is live; the remaining 490,098 m³/yr is dead volume. The compiled
dataset is live-only, so the plan enforces the 477,707 m³/yr live maximum and
**defers the dead component**. The adopted mills are `BC-SAW-697` and
`BC-SAW-810` (both 100 Mile House). The November 2013 rationale and 2012 data
package are local. The full record is in `docs/TSA23_SETUP.md` and
`runtime/industrial/tsa23_setup/verification.json`.

| KPI | Value |
|---|---:|
| AAC | 967,805 m³/yr (live max 477,707) |
| Dead component | 490,098 m³/yr (deferred) |
| THLB | 670,372 ha |
| Candidate pool | 20,000 blocks, 47.45M m³ |
| Route | 1,188 component bridges / 291.6 km; 7,782.5 km spurs; 2 mills |
| 10-year live production | 4,777,070 m³ |
| Objective | 93,278,922 CAD |
| Termination | optimal |
| Solve / build | 10.8 s / 277.7 s |

The TSA 23 constraint register has 12 embedded THLB netdowns, 6 applied
constraints, 10 deferred spatial layers (dead component, OGMA,
riparian/lakeshore, UWR, VQO, community watershed, seral, First Nations cultural
areas, MPB dead pine, marginally economic types), 6 deferred aspatial
constraints (NRL, area-based tenures, MPB mortality, log grade, future roads,
site productivity), and 4 not-modelled items (spatial block patterns, climate,
partial harvesting, future forest health).

**Key caveats:** the 490,098 m³/yr dead component is 50.6% of the AAC and is not
modelled; dead pine has a 15-year shelf life and 41 million m³ was killed. NRL
(15,000 m³/yr), area-based tenures (+22,000 m³/yr), MPB mortality
(+20,000 m³/yr) and log grade (+5%) are embedded in the AAC but not applied. The
291.6 km of component bridges is severe.

## 42. TSA 24 — Prince George (North)

TSA 24 is **Prince George**. It is built through a 10-year tactical plan at the
2025 CF K1N-adjusted AAC of 6,917,231 m³/yr (the 2017 two-tier AAC was 8.35M
for five years and 7.35M thereafter). The supply-block A/B (1.5M), other supply
block (5.1M, incl. 62k deciduous) and bioenergy (750k) partitions are **deferred**
because the boundaries/attributes are not local. The adopted mills are
`BC-SAW-1472`, `BC-SAW-210`, `BC-SAW-1014`, `BC-SAW-389`, `BC-SAW-1387` and
`BC-SAW-1253`. The October 2017 rationale and 2015 data package are local. The
full record is in `docs/TSA24_SETUP.md` and
`runtime/industrial/tsa24_setup/verification.json`.

| KPI | Value |
|---|---:|
| AAC | 6,917,231 m³/yr |
| THLB | 3,070,301 ha |
| Candidate pool | 20,000 blocks, 109.47M m³ |
| Route | 3,775 component bridges / 722.4 km; 26,077.1 km spurs; 6 mills |
| 10-year production | 69,172,310 m³ |
| Objective | 2,713,775,722 CAD |
| Termination | optimal |
| Solve / build | 20.4 s / 313.0 s |

The TSA 24 constraint register has 13 embedded THLB netdowns, 5 applied
constraints, 10 deferred spatial layers (A/B partition, C-H partition,
bioenergy partition, UWR-7-026, proposed FSWs, Tl'oba WHA, OGMA/seral, VQO,
caribou/grizzly, area-based tenure undercount), 6 deferred aspatial constraints
(balsam decline, MPB/spruce beetle, managed-stand yield, NRL, grade 4,
climate/cumulative effects), and 4 not-modelled items (spatial block patterns,
partial harvesting, future forest health, carbon).

**Key caveats:** the supply-block, bioenergy and deciduous partitions are not
enforced. UWR-7-026 (40,000 ha caribou core + 100,000 ha conditional moose) was
established after the data package. New area-based tenures remove 72,720 ha
(2.3%) beyond the base case. Balsam-leading stands in A/B have a 23% volume
reduction. The 722 km of component bridges is severe.

## 43. TSA 25 — Haida Gwaii (Coast)

TSA 25 is **Haida Gwaii**. It is built through a 10-year tactical plan at the
2021 FNWL N1G-adjusted AAC of 272,061 m³/yr (the October 2020 AAC was 398,000
m³/yr with a 145,000 m³/yr red/yellow cedar cap). The instance uses the
`compiled-btc`/`base_case_btc` dataset, not the usual TSR dataset. The adopted
mills are `BC-SAW-5` and `BC-SAW-1316` (both Port Clements). The October 2020
rationale and November 2011 data package are local. The full record is in
`docs/TSA25_SETUP.md` and `runtime/industrial/tsa25_setup/verification.json`.

| KPI | Value |
|---|---:|
| AAC | 272,061 m³/yr |
| Cedar cap (2020) | 145,000 m³/yr (deferred) |
| THLB | 91,091 ha |
| Candidate pool | 20,000 blocks, 10.15M m³ |
| Route | 325 component bridges / 61.8 km; 16,697.7 km spurs; 2 mills |
| 10-year production | 2,720,610 m³ |
| Objective | 71,187,192 CAD |
| Termination | optimal |
| Solve / build | 10.7 s / 268.4 s |

The TSA 25 constraint register has 13 embedded THLB netdowns, 5 applied
constraints, 9 deferred spatial layers (cedar cap, Mosquito Lake/Slatechuck,
karst, VQO, OGMA/old forest, stand-level retention, wildlife,
cultural/monumental cedar, isolated areas), 7 deferred aspatial constraints
(woodlots, municipal lands, economic operability, genetic gain, waste/grade 4,
undercut, climate/carbon), and 4 not-modelled items (partial harvesting, future
forest health, carbon, community-watershed ECA).

**Key caveats:** the compiled species data severely undercounts cedar — the plan
harvests 36,685 m³/yr from cedar-leading blocks versus a 226,530 m³/yr historical
average, so the plan is not cedar-representative. VRI coverage is sparse (1,426
stands / 13,937 ha). The 16,698 km of spurs is severe.

## 44. TSA 26 — Quesnel (South)

TSA 26 is **Quesnel**. It is built through a 10-year live conifer tactical plan
at the 2024 Three Rivers CFA-adjusted live conifer partition of 1,207,150
m³/yr. The 2017 AAC was 2,607,000 m³/yr with 1,250,000 live conifer, 1,230,000
dead and 127,000 deciduous-leading. The 2024 CFA reduced the total AAC to
2,537,081; the CFA carries 42,850 conifer + 10,000 deciduous, and the residual
17,069 is attributed to the dead partition. The partition-level split is
**inferred**, not published. Adopted mills are `BC-SAW-1253` (Quesnel) and
`BC-SAW-1387` (Hixon). The June 2017 rationale and 2015 data package are local.
The full record is in `docs/TSA26_SETUP.md` and
`runtime/industrial/tsa26_setup/verification.json`.

| KPI | Value |
|---|---:|
| AAC (total) | 2,537,081 m³/yr |
| Live conifer partition | 1,207,150 m³/yr |
| Dead partition (deferred) | 1,212,931 m³/yr |
| Deciduous partition (deferred) | 117,000 m³/yr |
| THLB | 1,020,699 ha |
| Candidate pool | 20,000 blocks, 51.66M m³ |
| Route | 2,159 component bridges / 548.5 km; 16,782.9 km spurs; 2 mills |
| 10-year production | 12,071,500 m³ |
| Objective | 284,657,619 CAD |
| Termination | optimal |
| Solve / build | 11.8 s / 269.7 s |

The TSA 26 constraint register has 13 embedded THLB netdowns, 5 applied
constraints, 10 deferred spatial layers (dead partition, deciduous partition,
OGMA/old-seral, VQO, mule deer winter range, caribou, other wildlife,
riparian/community watersheds, trails/cultural heritage, adjacency), 7 deferred
aspatial constraints (non-pine partition, MPB unsalvaged losses, spruce beetle,
grade 4/waste, genetic gain, climate/cumulative effects, harvest performance),
and 4 not-modelled items (partial harvesting, future forest health, carbon,
community-watershed ECA).

**Key caveats:** the partition-level CFA split is inferred from the 69,919
total reduction and the CFA's 42,850 conifer + 10,000 deciduous allocation.
The dead partition has a five-year shelf life and is not planned. Deciduous
leading stands are excluded from the live conifer pool, so the 117,000 m³/yr
deciduous partition is not planned. OGMA (83,881 ha), VQO (66,144 ha), mule
deer, caribou, riparian and cultural layers are embedded or deferred, not
re-verified. The 548.5 km of component bridges and 16,783 km of spurs are
severe.

## 45. TSA 27 — Revelstoke (South)

TSA 27 is **Revelstoke**. It is built through a 10-year tactical plan at the
2011 AAC of 225,000 m³/yr. The determination has **no AAC partitions**. The
instance THLB is 51,454 ha (the official 2009 layer scaled to the 2022 Table 14
target); the 2011 rationale THLB is 57,908 ha. The plan uses the smaller
instance THLB, which is conservative. Adopted mills are `BC-SAW-281`
(Revelstoke, Gorman/Downie), `BC-SAW-1704` (Revelstoke, Joe Kozek) and
`BC-SAW-704` (Malakwa, Hyde). The July 2011 rationale and November 2009 data
package are local. The full record is in `docs/TSA27_SETUP.md` and
`runtime/industrial/tsa27_setup/verification.json`.

| KPI | Value |
|---|---:|
| AAC | 225,000 m³/yr |
| AAC partitions | none |
| THLB (instance / rationale) | 51,454 / 57,908 ha |
| Candidate pool | 3,142 blocks, 7.92M m³ |
| Route | 102 component bridges / 18.8 km; 3,215.0 km spurs; 3 mills |
| 10-year production | 2,250,000 m³ |
| Objective | 48,388,328 CAD |
| Termination | optimal |
| Solve / build | 1.6 s / 6.5 s |

The TSA 27 constraint register has 13 embedded THLB netdowns, 5 applied
constraints, 9 deferred spatial layers (OGMA/MOGMA, caribou, UWR, VQO, grizzly,
wildlife tree retention, problem forest types, deciduous-leading stands,
riparian/trails/cultural), 7 deferred aspatial constraints (deciduous volume,
VRI audit, dead potential, managed-stand age/genetic gain, hemlock harvest
decline, climate/cumulative effects, harvest performance), and 4 not-modelled
items (partial harvesting, future forest health, carbon, community-watershed
ECA).

**Key caveats:** the instance THLB is 51,454 ha versus 57,908 ha in the 2011
rationale, so the plan is conservative on land base; the AAC is based on the
larger rationale THLB. 373 of 4,166 scheduled blocks (9%) lack geometry; a
further 546 have zero live volume and 105 are deciduous-leading, leaving 3,142
candidate blocks. The AAC of 225,000 is above the base-case initial 207,000 but
the rationale's adjustments imply about 226,000. Dead potential is embedded in
the AAC but not separately attributed. The 3,215 km of spurs and 18.8 km of
bridges are severe.

## Build-out status (updated after TSA 46/47)

All 35 validated instances have 10-year plans, and TSA 46 (GBR North) and TSA
47 (GBR South) now have **screening-only** 10-year plans built on reconstructed
full VRI geometry and spatial VRI/FEMIC THLB patterns. No TSA remains blocked.

| Status | Count | TSA codes |
|---|---:|---|
| Validated 10-year plans | 35 | 01, 02, 03, 04, 05, 07, 08, 09, 10, 11, 12, 13, 14, 15, 16, 17, 18, 20, 22, 23, 24, 25, 26, 27, 29, 30, 31, 38, 39, 40, 41, 43, 44, 45, 48 |
| Screening-only GBR plans | 2 | 46, 47 |
| Blocked | 0 | — |

Each instance has a setup note (`docs/TSA*_SETUP.md`), constraint register
(`docs/TSA*_CONSTRAINTS.md` and
`runtime/industrial/tsa*_setup/constraint_register.json`), verification JSON
(`runtime/industrial/tsa*_setup/verification.json`), plan summary
(standard layout `tsa-instances-consistent/tsa-*/ws4/build/tsa*_tactical/summary.json`;
TSA 29 uses the live/dead `tsa29_tactical_10yr/summary.json` layout), route
summary and runbook section. TSA 46/47 use the spatial
`ws4/build/compiled-spatial` datasets and the
`tsa46_spatial_tactical` / `tsa47_spatial_tactical` plan summaries; they are
marked `screening_plan_complete`, not `tactical_plan_complete`.

## 46. TSA 46 — GBR North (Coast, spatial screening)

TSA 46 is **GBR North**. The AAC is 803,000 m³/yr from 2017-01-01, with
published partitions of 468,600 m³/yr (Crown land in the North Island Central
Coast district, outside the Owikeno Lake basin) and 113,200 m³/yr (western
redcedar/yellow cedar in the Coast Mountain district). The spatial THLB is
reconstructed from the full FEMIC/VRI fragment geometry and the
`thlb_calibrated_checkpoint`, then calibrated to the published AAC/MAI target
of 176,670.2784 ha. The compiled dataset reports exactly 176,670.278 ha managed
and 2,199,007 ha NTHLB. The official FAIB GDB total is 207,622 ha across three
old-TSA vintages; it is Access Only and comparison-only.

| KPI | Value |
|---|---:|
| AAC | 803,000 m³/yr |
| Spatial AFLB / THLB / NTHLB | 2,375,677 / 176,670 / 2,199,007 ha |
| Compiled blocks / THLB blocks | 169,554 / 27,672 |
| Geometry coverage | 169,554 / 169,554 (100%) |
| Candidate pool | 20,000 blocks, 62.27M m³, 128,185 ha |
| Route | 414 component bridges / 331.9 km; 36,502.6 km spurs; 3 mills |
| 10-year production | 8,030,000 m³ |
| Objective | 541,419,977 CAD |
| Termination | optimal |
| Solve / build | 14.0 s / 275.5 s |
| Transport share | 75.0% |

The spatial rebuild uses 160,816 within-polygon and 8,738 nearest-polygon
checkpoint matches; the calibration scale is 0.744568. The constraint register
has 13 embedded THLB netdowns, 5 applied constraints, 9 deferred spatial
layers, 7 deferred aspatial constraints and 4 not-modelled items. The published
partitions are documented but not enforced spatially. **Screening-only:** not a
TSR base case or an operational plan. The main caveats are the calibrated
(spatial, not official) THLB pattern, the 8,738 nearest matches, the
approximate origin/silv-state assignment and the transport-dominated objective.

## 47. TSA 47 — GBR South (Coast, spatial screening)

TSA 47 is **GBR South**. The AAC is 830,500 m³/yr from 2017-01-01, with no AAC
partitions; the apportionment is 608,445 m³/yr to the minister and 222,055
m³/yr to the timber sales manager. The spatial THLB is reconstructed from the
full FEMIC/VRI fragment geometry and the `thlb_calibrated_checkpoint`, then
calibrated to the published AAC/MAI target of 182,720.6304 ha. The compiled
dataset reports exactly 182,720.630 ha managed and 510,091 ha NTHLB. The
official FAIB GDB total is 180,577 ha across four old-TSA vintages (within
1.2%); it is Access Only and comparison-only.

| KPI | Value |
|---|---:|
| AAC | 830,500 m³/yr |
| Spatial AFLB / THLB / NTHLB | 692,812 / 182,721 / 510,091 ha |
| Compiled blocks / THLB blocks | 73,659 / 23,920 |
| Geometry coverage | 73,659 / 73,659 (100%) |
| Candidate pool | 23,920 blocks, 112.38M m³, 182,721 ha |
| Route | 804 component bridges / 440.8 km; 18,355.8 km spurs; 3 mills |
| 10-year production | 8,305,000 m³ |
| Objective | 386,189,462 CAD |
| Termination | optimal |
| Solve / build | 16.5 s / 404.8 s |
| Transport share | 63.7% |

The spatial rebuild uses 70,458 within-polygon and 3,201 nearest-polygon
checkpoint matches; the raw THLB area is 146,526 ha, and iterative
redistribution (first-pass scale 1.247017) reaches the 182,720.630 ha target
with 6,838 saturated blocks. The constraint register has 13 embedded THLB
netdowns, 5 applied constraints, 9 deferred spatial layers, 7 deferred aspatial
constraints and 4 not-modelled items. There is no AAC partition, but species
composition and cedar supply are not enforced. **Screening-only:** not a TSR
base case or an operational plan. The main caveats are the calibrated spatial
THLB pattern, the 3,201 nearest matches, the 6,838 saturated blocks, the
approximate origin/silv-state assignment and the transport-dominated objective.

## QA audit contract (2026-12-08)

`scripts/qa_report.py` now follows the current portal contract:

- the consistent instance bundle is the default; `TSA_INSTANCES_ROOT` overrides it;
- validated instances use their 200-year base-case run summary and the compiled
  dataset in `instance.json`;
- TSA 46/47 use `compiled-spatial`, the spatial THLB reconstruction and the
  10-year spatial plan;
- the catalog AAC table is authoritative for `Harvest/AAC`, and an
  instance/catalog mismatch is reported;
- even-flow base cases are reported as `even_flow`, not flagged as
  "not optimized";
- `Harvest/AAC` uses the actual run horizon, and `Managed m3/ha` uses managed
  standing volume and managed area.

Current output:

```text
instances: 37
valid: 37
validated: 35
screening: 2
optimized: 6
even_flow: 29
flagged: 6
aac_mismatch: 0
ndy_scenarios: 37
ndy_satisfied: 36
```

The remaining flags are two harvest-above-horizon cases, two even-flow
variability cases and the two GBR coastal old-growth volume flags; the repaired
yield curves removed the third harvest-above-horizon flag. Ending
inventory is reported as a formulation, not scored: every instance carries the stock NDY
target over the final five periods of its own base-case horizon (`p16-20` for the 200-year
base cases, `p6-10` for the 100-year ones), and the legacy 90% final-stock floor is retired.
Five instances (12, 13, 41, 43 on the TSR lane and 30 on the BTC lane) used to carry
tracks with no yield: the raw TIPSY input wrote VRI genus-level species codes (`B`, `H`,
`S`, `Ac`, `Mb`) that the BTC input template has no site-index column for and that
BatchTIPSY refuses, so those rows reached the model with an all-zero site index and came
back empty; deciduous analysis units were also integrated from the coniferous volume
column alone. The lane now remaps every species code to a BTC template code, computes the
site index from the Provincial Site Productivity raster over the analysis unit's stands
(falling back to the inventory site index where the raster has no coverage), re-runs
BatchTIPSY, integrates coniferous **and** deciduous merchantable volume, and syncs the
compiled curves (`scripts/rebuild_tsr_btc_lane.py`, `scripts/sync_compiled_curves.py`,
`scripts/rebuild_tsr_base_case.py`). Tests fail if a published dataset carries a
non-finite, all-zero or one-point managed yield curve. Per-instance results and method:
`docs/NDY_STOCK_ROLLOUT.md`. The 50%/70% capacity probe in `docs/CALIBRATION.md` is a
diagnostic, not a gate. The QA contract is
locked by `tests/test_qa_report.py`; the QA page and `docs/QA.md` use the same
payload.
