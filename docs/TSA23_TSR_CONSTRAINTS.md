# TSA 23 — TSR base-case constraint register

Source: `23ts13ra.pdf`, *100 Mile House TSA — Rationale for Allowable Annual Cut
Determination*, effective 7 November 2013.

This register separates what the TSR actually states from project assumptions and
from constraints that need spatial layers or legal-order values.

| # | Constraint | TSR rule / value | Source | WS4 representation | Status |
|---|---|---|---|---|---|
| 1 | AAC level | 2.0M m3/yr to 7 Nov 2018; 1.0M m3/yr thereafter | AAC determination | time-indexed harvest level targets | **conflicts with portal 967,805** |
| 2 | Live-tree partition | ≤500,000 m3/yr attributable to live trees in both AAC periods | AAC determination / AAC partition | `product.HarvestedVolume.managed.Total.CC` is live; `product.HarvestedVolume.managed.Dead.CC` is dead | **implemented from VRI live/dead volume; applies to the AAC adjustment, not the base-case 1.6M level** |
| 3 | Base-case harvest profile | 2.0M/yr for 7 years; 890k/yr for 48 years; linear rise to 1.6M by 2086; 1.6M thereafter | Base case, p. 9 | 20 × 10-year level/even-flow segments | partially implemented in `base_case.yaml` |
| 4 | Minimum harvest age | 60 years in the seed schedule | project base-case assumption, not stated as a TSR rule | CC treatment `minage="60"` in the matrix | **implemented** |
| 5 | Final managed stock | 90% of initial managed stock (project guard) | `base_case_stock_guard.yaml`, not TSR text | `feature.Yield.managed.Total` period 20 | implemented with corrected 82.04M floor |
| 6 | OGMA | permanent/rotating OGMA excluded from THLB; transitional until 2030; base case included 10% (7,859 ha), chief forester says 1% overestimate | OGMA section, p. 14 | spatial exclusion or 1% THLB deduction | **no OGMA layer in compiled dataset** |
| 7 | Riparian | 1.3% area reduction for riparian reserves; 0.7% for lakeshore management zones | Riparian section, p. 14 | THLB deduction | likely embedded in official THLB; confirm |
| 8 | Roads/trails/landings | 2.25% existing reduction; 1% future reduction after first harvest | Roads section, p. 13 | THLB/yield deduction | likely embedded in THLB; confirm |
| 9 | Silvicultural retention | 7% area reduction for clearcut-with-reserves; variable retention in Douglas-fir-leading stands | Silviculture section, p. 16 | yield/area reduction | **not explicit in compiled dataset** |
| 10 | Visual quality | scenic areas with legal VQOs; base case used visual procedures | Integrated resource management, p. 19 | spatial VQO targets | **no VQO layer/value in TSR text** |
| 11 | Wildlife habitat / community watershed | legal WHAs, general wildlife measures, one community watershed | Integrated resource management, p. 19 | spatial targets | **no layers/values in TSR text** |
| 12 | Moose | 7,645 ha wetlands; 6,766 ha excluded from THLB; high-value wetlands managed operationally | Moose section, p. 21 | THLB deduction | likely embedded; no spatial target |
| 13 | Old growth / mature seral | OGMA plus Regional Biodiversity Conservation Strategy mature-seral guidance | OGMA / biodiversity sections | seral-stage targets | **no numeric seral target in TSR text** |
| 14 | Wildlife tree patches | not quantified in the TSR rationale | — | retention target | **needs data/value** |
| 15 | Green-up / adjacency / opening size | base case did **not** simulate block patterns or spatial adjacency; used an aspatial recent-harvest area limit per landscape unit | Base case, p. 9 | topology/green-up/opening-size constraints | **numeric values not in TSR text** |
| 16 | Even-flow ±5% | project scenario assumption, not a TSR base-case rule | — | flow target | scenario choice |
| 17 | Non-recoverable losses | 15,000 m3/yr overestimate; 0.8/1.7/0.9% short/mid/long-term | Reasons for decision, p. 33 | volume adjustment | not currently applied |
| 18 | Deciduous partition | not required; deciduous-leading stands contribute ~85,000 m3/yr | Deciduous section | partition target | not implemented |
| 19 | MPB salvage shelf life | dead pine assumed commercial for 15 years after death | Base case, p. 9 | treatment eligibility / product curves | not explicit in current run |

## Open questions

1. Which AAC is authoritative for this run: TSR **1.0M m3/yr** after 2018, or portal **967,805 m3/yr**?
2. How should live-tree volume be represented? The current dataset has no live/dead partition account.
3. Should minimum harvest age 60 be a hard candidate filter, or only a seed-schedule assumption?
4. Do you have the Cariboo-Chilcotin Land Use Order / StTSM values for green-up, adjacency, opening size, VQO, OGMA, WTP, and seral targets?
5. Should riparian, roads, and retention deductions be treated as already embedded in the official THLB, or applied again?
6. For the TSR ramp period (periods 6–8), should we use the published per-period levels rather than forcing one even-flow level across the ramp?

## Legal-order constraints (CCLUP consolidated order, 6 Sep 2018)

The TSR rationale references the Cariboo-Chilcotin Land Use Order. The
consolidated order adds these quantitative or spatial rules:

| Constraint | Legal-order rule | Spatial dataset |
|---|---|---|
| Wildlife tree retention | Schedule 1 gives a target by landscape unit and BEC unit, generally 0–11% of gross harvest area | landscape units + BEC |
| OGMA | permanent-static, permanent-rotating, and transition OGMAs are no-harvest | `Cariboo-Chilcotin Old Growth Management Areas` |
| Critical fish habitat | no-harvest | `Cariboo-Chilcotin Critical Habitat for Fish` |
| Community areas of special concern | no-harvest | `Cariboo-Chilcotin CASC` |
| Lakeshore management | classes A–E: no harvest to 100% disturbance limits, 20-year re-entry, opening-size limits of 5 or 10 ha | `Cariboo-Chilcotin Lakeshore Classes` |
| Riparian reserve | no-harvest; 10 m reserve on selected L3/L1 lakes | stream/lake riparian mapping |
| Mature birch | retain at least 40% of existing mature birch in four named landscape units | `Cariboo-Chilcotin Birch Areas for First Nations` |
| Scenic areas | maintain VQOs | `Cariboo-Chilcotin Scenic Areas` / corridors |
| Trails | 50 m management zone each side, 85% basal-area retention | `Cariboo-Chilcotin Trails` |
| Moose | retain security/thermal cover adjacent to high-value wetlands | `Cariboo-Chilcotin High Value Wetlands for Moose` |
| Grizzly | retain security cover and berry production in capable units | `Cariboo-Chilcotin Grizzly Bear Capability` |

The order does **not** set a general green-up period or general opening-size
limit. The only opening-size values are the lakeshore schedule's 5 ha and 10 ha
limits. The TSR base case explicitly did not simulate adjacency or block
patterns; it used an aspatial recently-harvested area limit per landscape unit.

## THLB definition

The rebuilt THLB is an **aspatial aggregate reconstruction**:

```text
TSA area                 1,237,626 ha
forested Crown land        839,789 ha
THLB                       670,372 ha
aggregate THLB deduction   169,417 ha
```

The 169,417 ha deduction is documented in
`tsa-instances-consistent/tsr/tsa-23/metadata/tsa23_thlb_netdown.recipe.yaml` as
covering inoperable, low-site, non-merchantable, WHA, recreation, roads, OGMA,
and other factors. It was applied as an aspatial fallback because the TSR does
not publish a net-area table and the public source layers are not a complete
exact-overlay set.

**Therefore OGMA, riparian, roads, WHA, and retention deductions should not be
applied again on top of the THLB without checking for double counting.**

## Live/dead implementation and the 2025 VRI limit

The live/dead dimension is now built from the 2025 VRI:

- `DEAD_STAND_VOLUME_175` and `LIVE_STAND_VOLUME_175` from the official THLB
  overlay checkpoint;
- 11 dead classes (0 = none, 1–10 = deciles of positive dead volume);
- `feature.DeadVolume` (standing dead volume) and
  `product.HarvestedVolume.managed.Dead.CC` (dead volume removed at harvest);
- CC minimum age 60 on every treatment.

The class means are area-weighted, so the matrix preserves the VRI dead total
of **6,699,620 m³** on the 584,958 ha managed natural baseline. The matrix is
`ws4/build/compiled-tsr-live-dead-v2`; it keeps the TSR-calibrated curves and
the **91,159,504.391 m³** initial managed stock. A full XML recompile from
`forestmodel_live_dead.xml` was also built, but it replaces those curves with
the FEMIC/BTC curves (61.9M m³ initial stock), so it is not the decision matrix.

The TSR first period requires about **10.5M m³ of dead volume** plus 6.17M m³
of live volume. The 2025 VRI has only 6.70M m³ of dead volume, and under the
500k/yr live cap at most about **3.24M m³** of it can be reached in the first
period. The TSR first-period total of 16.67M m³ is therefore not reproducible
with the 2025 VRI.

The verified TSR-profile result under the 90% final-stock guard is
**1.30M m³/yr** for periods 9–20. The 1.60M TSR long-term level fails the 90%
guard (the TSR base case itself ends at 78.32M, or 85.9%).

Replacing the stock floor with a **non-declining-yield (NDY) target on the last
50 years** (periods 11–15 of a 150-year horizon) and removing the floor gives a
better natural landing point: **1.50M m³/yr** for periods 9–15, with a final
managed stock of **82.39M m³** — essentially the old 90% floor without imposing
it. The 1.60M TSR level is feasible on harvest and NDY but ends at 74.65M,
below the old floor. NDY on harvest alone does not prevent stock depletion at
1.80M/2.00M, where the harvest stays flat while the stock falls to 59.3M/44.2M.

See `docs/TSA23_LIVE_DEAD_RUN.md` for the full result and the open decisions.

## Open questions (updated)

1. **Dead-volume vintage:** should the 2012 TSR dead-volume inventory be used to
   reproduce the 1.60M base case, or is the 2025 VRI the accepted source?
2. **Stock floor:** is the 90% final-stock guard a hard project rule, or should
   the TSR's own 78.32M (85.9%) be used?
3. **Live cap:** is the 500k/yr live partition a base-case constraint or only
   part of the chief forester's AAC adjustment?
