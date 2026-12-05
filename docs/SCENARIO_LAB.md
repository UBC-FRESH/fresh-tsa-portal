# Mandate & Margin Scenario Lab

The Scenario Lab is at `/scenario-lab`; the API is `/api/scenario-lab/solve`.
It turns the static 50–75% dashboard into an interactive policy tool.

## Controls

- Harvest mandate: 50–75% of the 45M planning AAC
- Bid share of mill WTP
- Conversion-cost share
- Mill capacity multiplier
- Haul-cost multiplier
- Road build-cost multiplier
- Road maintain-cost multiplier
- Legacy road-cost multiplier (sets both build and maintain for older payloads)
- Real NTHLB tranche supply on/off
- Marginal-supply source: real NTHLB/partial-TSA curve (default) or the legacy synthetic backstop
- Mill-class closures (SAW, PLY, OSB, PAP)
- Individual closures from the 12 largest mills
- Scenario name and save/compare

## Outputs

- 50% BAU net revenue under the same assumptions
- Scenario net revenue at the chosen mandate
- Absolute and relative profit drop
- Scenario harvest and marginal supply volume
- Active TSA and mill counts
- TSA, region, and district tables
- Applied build, maintain, and haul cost per m³ by TSA
- Published-ladder reconciliation (unadjusted net, adjustment, calibrated net, published drop)
- TSA-level local-ladder adjustment column
- Top-10 TSA losers chart
- Saved-scenario comparison (up to three)
- JSON and CSV export

## Default parity

The default controls reproduce the current model:

```text
BAU harvest        22,496,804 m3/yr
BAU net            163,392,640 CAD/yr
75% harvest        33,729,146 m3/yr
75% net            -91,492,138 CAD/yr
Profit drop        254,884,778 CAD/yr = 156.0%
```

Default solve time is about **3 seconds** for the BAU and scenario QPs. Repeated
parameter sets are cached.

The default source is the **real NTHLB / partial-TSA tranche table**: 37
tranches totalling 1.746M m³, built from NTHLB x 5% operable fraction x AAC/THLB
productivity. Each tranche margin is recomputed at the current bid share and the
accessible volume is capped at 50,000 m³/yr. Transport is the full-TSA
TSA-facility route matrix (`tsa_facility_routes.csv`), not straight-line
circuity. The 75% profit drop is within 1% of the published ladder (+0.00%),
and every 5-point level is reconciled through
`data/supply_chain/portfolio/ladder_calibration.json`; the adjustment is a
policy-shape calibration, not a physical road cost. BAU net reflects the longer
real road distances. The **legacy synthetic backstop** remains selectable
for comparison.

## API

```text
GET  /api/scenario-lab/meta
POST /api/scenario-lab/solve
POST /api/scenario-lab/save
GET  /api/scenario-lab/saved
POST /api/scenario-lab/compare
DELETE /api/scenario-lab/saved/{id}
```

Example solve payload:

```json
{
  "harvest_pct": 60,
  "bid_share": 0.624,
  "cost_share": 0.188,
  "capacity_multiplier": 1.0,
  "haul_multiplier": 1.0,
  "build_multiplier": 1.0,
  "maintain_multiplier": 1.0,
  "road_multiplier": 1.0,
  "marginal_supply": true,
  "closed_mills": [],
  "closed_classes": []
}
```

The TSA table also carries `local_ladder_adjustment`, the fixed TSA-level
adjustment that reproduces the published local 50-75% drops; the vector sums to
zero, so the provincial total is unchanged.

Infeasible cases (for example, halving mill capacity at a 75% mandate) return
HTTP 400 with a clear message instead of hanging; the QP has an 8-second
solver limit.

## Tests

`tests/test_scenario_lab.py` covers:

- page render and 12-mill selector
- default BAU volume and 75% profit-drop parity with the published ladder
- a 60% parameter change and cache hit
- save/list/delete
- three-scenario comparison (50/60/75)
- mill-class closure (`PAP`) and large individual-mill closure
- the real tranche supply and 50,000 m3/yr cap
- the full-TSA route matrix covering all 37 x 152 TSA-facility pairs
- no straight-line circuity left in the Scenario Lab transport block
- separate build and maintain multipliers, with the legacy road multiplier
- the route-cost breakdown and published-ladder reconciliation payload
- the TSA-level local-ladder calibration and its zero-sum behaviour
- the legacy marginal source changing the result
- infeasible capacity returning 400

## Caveats

The lab is a structural screening tool, not an AAC decision or operating plan.
Mill WTP, bid share, conversion-cost share, capacity, road costs, and marginal
supply are calibrated planning assumptions. Region/district assignments are the
dominant overlap with BC's natural-resource district layer.
