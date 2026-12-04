# Mandate & Margin Scenario Lab

The Scenario Lab is at `/scenario-lab`; the API is `/api/scenario-lab/solve`.
It turns the static 50–75% dashboard into an interactive policy tool.

## Controls

- Harvest mandate: 50–75% of the 45M planning AAC
- Bid share of mill WTP
- Conversion-cost share
- Mill capacity multiplier
- Haul-cost multiplier
- Road-cost multiplier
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
- Top-10 TSA losers chart
- Saved-scenario comparison (up to three)
- JSON and CSV export

## Default parity

The default controls reproduce the current model:

```text
BAU harvest        22,499,948 m3/yr
BAU net            185,537,528 CAD/yr
75% harvest        33,731,742 m3/yr
75% net            -69,169,258 CAD/yr
Profit drop        254,706,786 CAD/yr = 137.3%
```

Default solve time is about **3 seconds** for the BAU and scenario QPs. Repeated
parameter sets are cached.

The default source is the **real NTHLB / partial-TSA tranche table**: 37
tranches totalling 1.746M m³, built from NTHLB x 5% operable fraction x AAC/THLB
productivity, with per-TSA mill-distance costs. Each tranche margin is recomputed
at the current bid share and the accessible volume is capped at 310,000 m³/yr.
The cap is the single parity parameter; the 50% BAU net and 75% profit drop are
both within 1% of the published ladder (BAU -0.34%, drop -0.07%). The **legacy
synthetic backstop** remains selectable for comparison and reproduces the
original 186.16M BAU and 254.88M drop.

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
  "cost_share": 0.38,
  "capacity_multiplier": 1.0,
  "haul_multiplier": 1.0,
  "road_multiplier": 1.0,
  "marginal_supply": true,
  "closed_mills": [],
  "closed_classes": []
}
```

Infeasible cases (for example, halving mill capacity at a 75% mandate) return
HTTP 400 with a clear message instead of hanging; the QP has an 8-second
solver limit.

## Tests

`tests/test_scenario_lab.py` covers:

- page render and 12-mill selector
- default parity with the current BAU ladder
- a 60% parameter change and cache hit
- save/list/delete
- three-scenario comparison (50/60/75)
- mill-class closure (`PAP`) and large individual-mill closure
- the real tranche supply staying within 1% of the published ladder
- the legacy marginal source changing the result
- infeasible capacity returning 400

## Caveats

The lab is a structural screening tool, not an AAC decision or operating plan.
Mill WTP, bid share, conversion-cost share, capacity, road costs, and marginal
supply are calibrated planning assumptions. Region/district assignments are the
dominant overlap with BC's natural-resource district layer.
