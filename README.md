# BC Open Wood Supply Portal

A public, reproducible wood supply portal for all **37 current timber supply areas (TSAs)** in British Columbia.

Each TSA gets:

- a real TSA boundary from the provincial `FADM_TSA` layer;
- a catalog row with the current Chief Forester AAC and effective date;
- a **full FEMIC/VRI/VDYP/TIPSY WS4** instance, with a Proxy THLB split;
- a 100-year even-flow harvest schedule and a FHOPS first-period pilot;
- a portal page with maps, volume summaries, model files, and explicit limits.

This is a **full-coverage research portal**, not a calibrated TSA timber supply analysis. The consistent **DataLad bundle** contains all 37 TSAs built through FEMIC, VDYP, TIPSY, Patchworks, WS4, and the Proxy THLB. The original lab-archive instances remain preserved in this repository for provenance.

![Portal catalog](docs/screenshots/index.png)

## Status

- Catalog: **37/37** current TSAs.
- Province AAC represented: **44,390,876 m³/yr**.
- **BC-scale status: 35 validated (34 non-TSA-07 + TSA 07), 2 GBR screening-only. The v1/v1.1 releases are withdrawn.**
- Provenance gate: **passes** (`make check-provenance` exits 0).
- Validated AAC total: **42,757,376 m³/yr**; validated AFLB **39,125,116 ha**; THLB **18,180,525 ha**.
- Base-case target (200 years): **9.221B m³**; scheduled **9.225B m³**, mean **46.12M m³/yr**.
- Simulated from the seed schedules: **9.225B m³**, mean **46.12M m³/yr**; all 35 contract-governed models meet every active published target exactly (objective 0.0, exact replay).
- Release bundle: `releases/bc-scale-v1.7/` with pinned instances, provincial rollup and `SHA256SUMS`.
- Portal: FastAPI app with a province map, searchable catalog, per-TSA pages, a release page, and a rich analytics dashboard.
- Routes: `/`, `/dashboard`, `/scenario-lab`, `/release`, `/tsa/<slug>`, `/qa`, `/about`, `/api/dashboard`, `/api/scenario-lab/solve`, `/api/catalog`, `/api/health`, `/api/release`, `/docs`.
- Maturity: validated 200-year base-case reproductions on published TSR landbases. Not AAC determinations, operational plans, or carbon claims.

## Analytics dashboard

`/dashboard` is the standard indicator dashboard for all 37 TSAs, all of BC, the
8 natural-resource regions, and the 23 natural-resource districts. It carries
AAC, land base, base-case harvest, mill-gate BAU net revenue, the 50–75% forced
harvest ladder, profit drops, marginal supply, facilities, and roads. The JSON
payload is `/api/dashboard`; the build script is
`scripts/build_portal_dashboard.py`.

Region and district assignments are the dominant polygon overlap with BC's
`ADM_NR_DISTRICTS_SPG` layer. Contact links go to the provincial region and
district contacts page. See `docs/DASHBOARD.md`.

## Scenario Lab

`/scenario-lab` is the interactive Mandate & Margin lab. It recomputes the 50%
BAU and a user-selected 50–75% mandate under adjustable bid share,
conversion-cost share, mill capacity/closures, and road/haul multipliers. Results
are available by TSA, district, region, and province, with save/compare and
JSON/CSV export.  Separate build and maintain road multipliers show the applied
route-cost composition, a published-ladder panel shows the unadjusted net,
per-m3 calibration, calibrated net, and reference profit drop, and the TSA table
carries the local-ladder adjustment that reproduces the published local drops. The default run reproduces the recalibrated dashboard:
22.5M m3/yr BAU, $163.39M net, and -$91.49M at 75% (a $254.88M profit drop,
within 1% of the published $254.88M estimate, with every 5-point level calibrated to the published drop curve). See `docs/SCENARIO_LAB.md`.

## Real-data hardening

All 37 route bundles — the 33 generic industrial bundles, TSA 23/27, and TSA
46/47 GBR route-only bundles — use the same TSA-boundary DRA/FTEN compilation
pipeline rather than dedicated or generic lattices. The 40 blocks
per bundle are the demand/linkage sample, not the road AOI, and every bundle
records `road_scope: "TSA boundary"` and `linkage_scope: "40-block demand
sample"`. The route bundles total 9,738,517 segments (9,703,838 existing DRA/FTEN and
34,679 potential). The industrial min-cost/max-profit LP now uses route-specific
haul, potential build, and potential maintain costs rebuilt from those graphs:
13,941 graph routes, 899 documented potential bridges, and zero block-route
fallbacks.  Potential road costs are shared by the blocks that use each segment
on their route to the same facility, and the bundle reconciliation has zero
residual.  WS4 route accounts read the same allocation through
`road_network/route_cost_allocation.csv`; the TSA 01 50%/75% pilot route totals
match `block_routes.csv` with sub-cent residuals.  All 37 bundles, including the
TSA 46/47 route-only bundles, now carry the allocation.  `scripts/audit_model_consistency.py`
runs the end-to-end release gate (222 checks across bundles, matrix, ladders,
dashboard, and WS4). The normalized road rule includes resource/unclassified DRA roads as well as
public paved roads and active FTEN roads; the coverage audit is
`data/supply_chain/portfolio/road_coverage_audit.csv`. The Scenario Lab TSA-mill
matrix has 5,624 real-graph rows for all 37 TSAs and 0 fallback rows. The Scenario Lab defaults to
the 37 real NTHLB/partial-TSA tranches (1.746M m³ potential) with a
50,000 m³/yr accessible cap and the full-TSA TSA-facility route matrix carrying
route-specific road and haul costs; the legacy synthetic backstop remains selectable. See `docs/SUPPLY_CHAIN.md` and `docs/SCENARIO_LAB.md`.

## Requirements

- Python 3.11+
- `pandoc` is not needed here; this is a FastAPI portal.
- `ws4` and `fhops` CLIs on `PATH` for the build.
- `geopandas`, `shapely`, `pandas`, `fastapi`, `uvicorn`, `jinja2`, `pyyaml` (installed by `pip install -e ".[dev]"`).
- For the full pipeline, apply `patches/femic-export-filter.patch` and `patches/femic-au-mapping.patch` to FEMIC. The first drops degenerate point fragments before the Patchworks shapefile export; the second tolerates a few orphan VDYP curves and fills AU site-index gaps.

## Quick start

Runtime data is distributed separately from git (about 1.3 GB unpacked, 327 MB
compressed):

```bash
tar -xzf dist/instances-YYYYMMDD.tar.gz
pip install -e ".[dev]"
./scripts/run_portal.sh
# http://127.0.0.1:8794/
```

The portal prefers `../tsa-instances-consistent` when that bundle is checked
out beside the portal, so the rebuilt instances and their model files are served
by default. If the bundle is absent it falls back to the archive instances in
`./instances`. Set `TSA_INSTANCES_ROOT` to override either choice.

For a network deployment:

```bash
HOST=0.0.0.0 PORT=8794 ./scripts/run_portal.sh
./scripts/check_deployment.sh http://<host-ip>:8794
```

See `docs/DEPLOYMENT.md` for systemd, Docker, TLS, and packaging, and
`docs/CALIBRATION.md` for AAC-capacity findings. Port 8000 is
occupied by JupyterHub in the shared development container; use 8080 or any free
port there.

To rebuild the instances from public data:

```bash
make full    # full VRI -> FEMIC -> VDYP -> TIPSY -> Patchworks -> WS4
make thlb    # Proxy THLB split + even-flow schedules
make qa      # validate datasets and refresh the QA report
```

## Consistent DataLad bundle

The 37 consistently built instances live in a separate DataLad dataset:

```text
../tsa-instances-consistent
```

It contains only `tsa-*/` instance directories, with large files in git-annex.
The original archive instances in `instances/` are not modified by this bundle.

```bash
datalad install ../tsa-instances-consistent  # the bundle sits next to this repository
cd tsa-instances-consistent
datalad get .
```

Serve the portal against the consistent bundle:

```bash
TSA_INSTANCES_ROOT=../tsa-instances-consistent \
  HOST=0.0.0.0 PORT=8080 ./scripts/run_portal.sh
```

## Design

See [`docs/DESIGN.md`](docs/DESIGN.md) for the architecture, instance contract, maturity ladder, and failure modes.

## Verification

See [`docs/VERIFICATION.md`](docs/VERIFICATION.md) for the 37-row end-to-end check, test results, and screenshots. The short version:

```bash
python scripts/verify.py
python -m pytest -q
```

## Data sources

- **TSA boundaries:** BC Geographic Warehouse `WHSE_ADMIN_BOUNDARIES.FADM_TSA`, local mirror at `../femic/external/femic-public-data/data/bc/tsa/FADM_TSA.gdb`.
- **AAC:** Province of BC, *Allowable Annual Cut – Timber Supply Areas* (current values, accessed November 2026). TSA 44 Pacific combines the published GBR and non-GBR AAC components.
- **Full WS4 data:** FEMIC/VRI/VDYP/TIPSY builds for all 37 TSAs; ten come from the lab archive, the rest from the full-VRI batch pipeline.
- **Spatial units:** full instances use their VRI-derived fragments. Gross TSA area is the dissolved FADM_TSA polygon area and may exceed BC's land area because it includes water and administrative extent.

## Model contract

Each `instances/tsa-XX/` contains:

```text
instance.json
ws4/
  recipe.xml
  fragments.geojson
  build/compiled/          # retained legacy screening dataset
  build/compiled-full/     # full dataset used by the portal
  schedules/optimized.csv  # 100-year even-flow schedule
  runs/full_harvest/
  summary.json
fhops/
  scenario.yaml
  data/*.csv
  heur_solution.csv
  summary.json
```

Full instances are either promoted from existing FEMIC/WS4 archive datasets with `scripts/promote_full_instances.py` or built at full VRI scale with `scripts/build_full_batch.py`. The consistent builds then receive a Proxy THLB split (`scripts/promote_thlb_optimized_batch.py`) and an even-flow schedule (`scripts/build_greedy_schedule.py`). The FHOPS scenario is validated and solved with `fhops validate` and `fhops solve-heur`.

## Limitations

- The original archive instances preserved in `instances/` keep their lab land-base assumptions; the DataLad consistent bundle replaces them for analysis.
- The Proxy THLB is a strategic land base, not an operational operability model.
- Harvest schedules are volume-paced even-flow, not spatially optimized openings or a full TSA timber supply analysis.
- Species without a TIPSY table use documented proxies (for example `BL -> AT`); they can distort species-level volumes.
- The FHOPS scenario is a first-period integration pilot, not a production operating plan.
- TFLs are out of scope; this portal covers the 37 TSAs.

## Rebuilding instances

The full build path is documented in [`docs/FULL_PIPELINE.md`](docs/FULL_PIPELINE.md).
The short version:

```bash
# Full VRI for one or more TSAs
python scripts/build_full_batch.py --only tsa-02,tsa-03 --jobs 1

# Proxy THLB + even-flow schedules for all local builds
python scripts/promote_thlb_optimized_batch.py --jobs 4

# Validate and refresh the QA report
python scripts/qa_report.py
```

For a deliberate sample during pipeline development:

```bash
python scripts/build_full_batch.py --only tsa-02 --vri-rows 500
```
