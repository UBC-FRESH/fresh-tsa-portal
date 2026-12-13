# TSA 23 — live/dead rebuild and TSR-profile run

## What was built

The existing `compiled-tsr` matrix carries the TSR-calibrated yield curves and the
**91,159,504.391 m³** initial managed stock used by the earlier max-flow work.
Recompiling from the current FEMIC ForestModelXML changes those curves (the XML
build gives a 61.9M m³ initial stock), so the live/dead rebuild expands the
existing matrix instead of replacing its curves:

```text
compiled-tsr
  + VRI dead-volume classes (11 classes, 0 = none)
  + feature.DeadVolume
  + product.HarvestedVolume.managed.Dead.CC
  + CC minimum age 60 on every treatment
= compiled-tsr-live-dead-v2
```

The source is the 2025 VRI dead volume in
`provenance/tsa23_thlb_official_overlay_checkpoint.feather`, joined by
`SOURCE_FEATURE_ID` to the fragment inventory. The dead classes are deciles of
positive `DEAD_STAND_VOLUME_175`; class means are area-weighted, so the class
representation preserves the VRI total exactly.

| Item | Value |
|---|---:|
| Managed natural baseline area | 584,958.44 ha |
| VRI dead volume on that area | 6,699,620.00 m³ |
| Mean dead volume | 11.45 m³/ha |
| Dead classes | 11 (0–10) |
| Initial managed stock | 91,159,504.39 m³ |
| CC minimum age | 60 years |

The XML change is recorded in
`build/tsr-live-dead/forestmodel_live_dead.xml`. The final matrix is
`build/compiled-tsr-live-dead-v2` because a full recompile from that XML would
also replace the TSR-calibrated curves; that curve-source reconciliation is a
separate task.

## The TSR first-period problem

The TSR base case harvests **2.0M m³/yr for seven years**, of which no more than
**0.5M m³/yr is live**. That is about **10.5M m³ of dead volume** plus 3.5M m³
of live volume, and 6.17M m³ of live volume over the whole first 10-year period.

The 2025 VRI has only **6.70M m³** of dead volume on the managed natural
baseline. More importantly, dead volume is attached to stands that also carry
live volume. A diagnostic sort by dead/live ratio shows that under a 6.17M m³
live cap, at most about **3.2M m³ of dead volume** can be reached:

| Live cap | Live harvested | Dead reached | Dead/live |
|---:|---:|---:|---:|
| 5.0M m³ | 5.00M | 2.80M | 0.56 |
| 6.17M m³ | 6.17M | 3.24M | 0.53 |
| 8.9M m³ | 8.90M | 4.09M | 0.46 |

The TSR first-period total of 16.67M m³ is therefore **not reproducible with the
2025 VRI and the 500k/yr live cap**. The achievable first-period total is about
9.4M m³ (6.17M live + 3.24M dead).

## NDY replaces the final stock floor

The arbitrary final-stock floor was replaced with a **non-declining-yield (NDY)
target on the last 50 years** (periods 11–15 of a 150-year, 15-period horizon).
The TSR base case is 150 years, so the horizon is now 150 years, not 200. The
long-term harvest is free to take the shape the model chooses; the only
end-of-horizon condition is that live harvest does not decline over periods
11–15. No stock floor is applied.

### Result: 1.50M m³/yr long-term

| Long-term level | Final stock | NDY 11–15 | Verdict |
|---:|---:|---|---|
| 1.40M m³/yr | 90.23M | pass | feasible |
| 1.45M m³/yr | 86.29M | pass | feasible |
| **1.50M m³/yr** | **82.39M** | **pass** | **recommended** |
| 1.60M m³/yr (TSR) | 74.65M | pass | feasible, below the old floor |
| 1.80M m³/yr | 59.33M | pass | stock depletion |
| 2.00M m³/yr | 44.24M | pass | stock depletion |

The verified schedule is
`ws4/runs/base_case_live_dead_ndy_1500k/schedule.csv`. Every check passes:

```text
period 1 live          6,161,202  <= 6,170,000
periods 2-5 live       8.902-8.907M, even within 0.06%
periods 6-8 live       9.281 / 12.454 / 15.643M
periods 9-15 live      15.000-15.005M
NDY periods 11-15      worst change -0.009% (flat)
final managed stock    82,387,619  (no floor applied)
dead harvested         4,679,748 m3 total
dead in period 1       343,992 m3
```

The NDY approach lands the long-term harvest at **1.50M m³/yr** and the final
managed stock at **82.39M m³**, essentially the old 90% floor of 82.04M without
imposing it. The old fixed-floor run found only 1.30M because it also forced an
even-flow shape over 20 periods and a 200-year horizon; the 150-year NDY run
lets the long-term harvest settle at 1.50M.

### The 1.60M TSR level

The 1.60M TSR long-term level is feasible on harvest and NDY, but it ends at
**74.65M m³**, below both the old 90% floor (82.04M) and the TSR base case's own
78.32M. The 2025 VRI has 6.70M m³ of dead volume, not the 10.5M the TSR first
period assumes; the missing early salvage leaves an older forest and lowers the
end stock. The 2012 dead-volume inventory is still needed to reproduce the
1.60M TSR base case exactly.

### NDY on harvest does not prevent stock depletion by itself

At 1.80M and 2.00M the harvest is still non-declining, but the growing stock
falls to 59.3M and 44.2M. A flat harvest can be maintained by drawing down
stock, so NDY on harvest is necessary but not sufficient for an end-of-horizon
non-depletion test. The 1.50M level is the highest tested level that keeps the
final stock above the old 90% floor. If the intent is strictly to prevent stock
decline in the last 50 years, the NDY target must be applied to
`feature.Yield.managed.Total` (stock), not only to the harvest; that variant
forces a lower level and was not selected here.

## Why 1.60M cannot be recovered with the 2025 VRI

The TSR base case used the 2012 inventory, when much more MPB-killed pine was
still merchantable. The 2025 VRI has 6.70M m³ of dead volume, not 10.5M. The
missing dead volume means the first period cannot remove the same area of
over-mature stand as the TSR base case. Leaving that area standing creates an
older forest with lower growth, and the 1.60M long-term level cannot be
sustained at the TSR base case's own end stock.

1. **TSR reconstruction:** needs the 2012 dead-volume inventory (or the TSR
   data package) to reproduce the 1.60M base case.
2. **Current-VRI NDY result:** with the 2025 VRI and NDY on the last 50 years,
   the long-term level is **1.50M m³/yr**, ending at 82.39M m³.

## Files

| Path | Purpose |
|---|---|
| `ws4/build/compiled-tsr-live-dead-v2/` | live/dead matrix (91.16M initial stock) |
| `ws4/build/tsr-live-dead/forestmodel_live_dead.xml` | XML with DEAD state and CC minage 60 |
| `ws4/build/tsr-live-dead/dead_classes.csv` | class bounds, areas, area-weighted means |
| `ws4/runs/base_case_live_dead_1300k/schedule.csv` | fixed-floor 1.30M comparison run |
| `ws4/runs/base_case_live_dead_1300k/verification.json` | period values and checks |
| `ws4/runs/base_case_live_dead_1300k/targets.yaml` | target definitions |
| `ws4/runs/base_case_live_dead_ndy_1500k/schedule.csv` | verified NDY 1.50M schedule |
| `ws4/runs/base_case_live_dead_ndy_1500k/verification.json` | period values and NDY checks |
| `ws4/runs/base_case_live_dead_ndy_1500k/targets.yaml` | NDY target definitions |
| `fresh-tsa-portal/scripts/build_tsa23_live_dead_model.py` | VRI dead classes + XML |
| `fresh-tsa-portal/scripts/rebuild_tsa23_live_dead_matrix.py` | matrix expansion |

## Stock-NDY ending inventory (final five periods)

The end-of-horizon rule is now **NDY on managed growing stock over the final
five periods** (periods 16-20 of the 20-period base case), replacing the legacy
final-stock floor. The target file is
`ws4/targets/base_case_ndy_stock.yaml` and the run is
`ws4/runs/base_case_ndy_stock` (state-sa, seeded from the published base-case
schedule).

| Item | Value |
|---|---:|
| Iterations | 670,972 |
| Objective | 0.5396 (exact-match verified) |
| `flow.ndy` rows | 5 / 5 met |
| Stock p16..p20 changes | +551 / +780 / +434 / +1,044 / +894 m3 |
| Initial managed stock | 91,159,504 m3 |
| Final managed stock | 99,407,482 m3 |
| Final / initial managed stock | 1.0905 |
| Harvest p16..p20 | 14.0M / 14.6M / 14.9M / 15.2M / 15.4M m3 per period |

The stock-NDY variant holds the closing level slightly below the published
16M m3/period profile, as the earlier note predicted. The legacy final-stock
floor is retired for TSA 23; the same formulation is applied to every other
instance (see `docs/NDY_STOCK_ROLLOUT.md`).

## Open decisions

1. **Dead-volume vintage:** use the 2025 VRI (1.50M NDY result) or obtain the 2012
   TSR dead-volume inventory (needed for the 1.60M base case)?
2. **End-of-horizon rule:** resolved — NDY on `feature.Yield.managed.Total` over
   the final five periods (periods 16-20).
3. **Live cap:** is the 500k/yr live partition a base-case constraint or only
   part of the chief forester's AAC adjustment? If it is relaxed, the first
   period can harvest more dead volume and the TSR 1.60M base case may be
   recoverable.
