# Analytics dashboard

The portal dashboard is at `/dashboard`; the JSON payload is at `/api/dashboard`.

## Scopes

- **All BC** — provincial totals, the 50–75% profit ladder, and natural-resource region totals.
- **By TSA** — any one of the 37 TSAs: AAC, THLB, base-case harvest, BAU net revenue, 75% net, profit drop, marginal volume, sawlog share, mills, and road segments.
- **By region** — the 8 BC natural-resource regions, with district composition and the regional BAU/75% comparison.
- **By district** — all 23 natural-resource districts, with a top-10 profit-drop chart and the BC district-contact link.

Every scope uses the same indicators, so a user can move from the province to a district to a TSA without changing definitions.

## Indicators

| Indicator | Meaning |
|---|---|
| AAC | Current allowable annual cut; TSA 46/47 use the published GBR benchmarks |
| THLB / AFLB | Timber-harvesting and available forest land base |
| Base-case harvest | Executed schedule volume from the validated base case |
| BAU net | 50%-of-AAC mill-gate net revenue from the WTP QP reference with the real marginal supply |
| 75% net | Net revenue after forcing harvest to 75% with nonlinear targets |
| Profit drop | 50% BAU net minus 75% net, absolute and percent |
| Marginal volume | Real NTHLB tranche supply at the selected mandate |
| BAU net/m³ | Net revenue per harvested cubic metre |
| Loss per extra m³ | Profit drop divided by the extra volume |
| Facilities / roads | CLEWs mills and route segments behind the TSA bundle |

## Administrative geography

Region and district assignments are the **dominant polygon overlap** between each
TSA boundary and the BC natural-resource district layer
`WHSE_ADMIN_BOUNDARIES.ADM_NR_DISTRICTS_SPG`. The overlap share is stored on each
TSA record. Multi-district TSAs (e.g., Prince George, Pacific, Cascadia, GBR
North/South, North Island) use the dominant district and show the share.

Contact link:
https://www2.gov.bc.ca/gov/content/industry/forestry/managing-our-forest-resources/ministry-of-forests-lands-and-natural-resource-operations-region-district-contacts

## Build

```bash
python scripts/build_portal_dashboard.py
```

Inputs:

```text
data/catalog/tsa_catalog.json
data/supply_chain/portfolio/tsa_supply.csv
data/supply_chain/portfolio/tsa_admin_regions.csv
releases/bc-scale-v1.1/validated_instances.csv
data/supply_chain/portfolio/wtp_qp_local_profit_drop.csv
data/supply_chain/portfolio/wtp_qp_flows_50.csv
data/supply_chain/portfolio/wtp_qp_flows_75.csv
data/supply_chain/portfolio/wtp_qp_profit_drop.csv
data/supply_chain/portfolio/marginal_supply.json
data/supply_chain/facilities/facility_layer_summary.json
data/supply_chain/facilities/mill_wtp_summary.json
scenarios/industrial/tsa-*/summary.json
```

The district/region layers are cached at
`data/supply_chain/portfolio/bc_nr_districts.gpkg` and `bc_nr_regions.gpkg`.

## Tests

`tests/test_portal.py` covers the page, the JSON API, the 37/8/23 counts, the
$101.3M BAU total, the 50–75% ladder, and the TSA-01/24/46 district mappings.
