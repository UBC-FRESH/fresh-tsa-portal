# BC Open Wood Supply Portal

A public, reproducible wood supply portal for all **37 current timber supply areas (TSAs)** in British Columbia.

Each TSA gets:

- a real TSA boundary from the provincial `FADM_TSA` layer;
- a catalog row with the current Chief Forester AAC and effective date;
- a WS4 model instance — **full FEMIC/VRI/VDYP/TIPSY** where the lab archive has one, otherwise a labelled screening instance;
- a FHOPS operational scenario and heuristic solution for the first period;
- a portal page with maps, volume summaries, model files, and explicit limits.

This is a **full-coverage research portal**, not a calibrated TSA timber supply analysis. All 37 TSAs use full WS4 datasets: ten from the lab archive (TSA 08, 16, 24, 27, 29, 40, 41, 46, 47, 48) and 27 built at full VRI scale through FEMIC, VDYP, TIPSY, Patchworks, and WS4 (TSA 01–05, 07, 09–15, 17, 18, 20, 22, 23, 25, 26, 30, 31, 38, 39, 43, 44, 45).

![Portal catalog](docs/screenshots/index.png)

## Status

- Catalog: **37/37** current TSAs.
- Provinces AAC represented: **44,372,144 m³/yr**.
- Model instances: **37/37** WS4 + FHOPS builds.
- Full WS4: **37/37** — every TSA in the catalog.
- Screening WS4: **0/37**.
- Portal: FastAPI app with a province map, searchable catalog, and per-TSA pages.
- Routes: `/`, `/tsa/<slug>`, `/about`, `/api/catalog`, `/api/health`, `/docs`.
- Maturity: full public-data builds with diagnostic harvest samples. Do not use for AAC decisions, operational planning, or carbon claims.

## Requirements

- Python 3.11+
- `pandoc` is not needed here; this is a FastAPI portal.
- `ws4` and `fhops` CLIs on `PATH` for the build.
- `geopandas`, `shapely`, `pandas`, `fastapi`, `uvicorn`, `jinja2`, `pyyaml` (installed by `pip install -e ".[dev]"`).
- For the full pipeline, apply `patches/femic-export-filter.patch` and `patches/femic-au-mapping.patch` to FEMIC. The first drops degenerate point fragments before the Patchworks shapefile export; the second tolerates a few orphan VDYP curves and fills AU site-index gaps.

## Quick start

```bash
cd fresh-tsa-portal
python -m venv .venv
. .venv/bin/activate
pip install -e ".[dev]"

# 1. Build the catalog from FADM_TSA + config/tsa_aac.csv
python scripts/build_catalog.py

# 2. Build all 37 screening WS4 + FHOPS instances
python scripts/build_all.py

# 3. Promote the available full archive datasets
python scripts/promote_full_instances.py

# 4. Verify all 37 instances and portal routes
python scripts/verify.py

# 5. Run the automated tests
python -m pytest -q

# 6. Serve the portal
./scripts/run_portal.sh
# http://127.0.0.1:8794/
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
  build/compiled/          # screening compiled dataset
  build/compiled-full      # symlink to a full archive dataset (full instances)
  fragments.geojson
  schedules/screening.csv  # or full_sample.csv
  runs/screening/          # or full_harvest/
  summary.json
fhops/
  scenario.yaml
  data/*.csv
  heur_solution.csv
  summary.json
```

Full instances are either promoted from existing FEMIC/WS4 archive datasets with `scripts/promote_full_instances.py` or built at full VRI scale with `scripts/build_full_batch.py`. The full-model harvest series is a diagnostic sample schedule. The FHOPS scenario is validated and solved with `fhops validate` and `fhops solve-heur`.

## Limitations

- Full instances are imported archive datasets; their harvest series is a diagnostic sample schedule, not an optimized AAC plan.
- Screening instances use a generic yield curve and a deterministic age mosaic; they are not VRI.
- The FHOPS scenario is a first-period integration pilot, not a production operating plan.
- TFLs are out of scope; this portal covers the 37 TSAs.

## Roadmap to full instances

1. Promote the 10 full archive instances (done).
2. Use the full-pipeline pilot in [`docs/FULL_PIPELINE.md`](docs/FULL_PIPELINE.md) as the template for the remaining 27.
3. Scale the full pipeline from sampled VRI to full VRI per TSA.
4. Add optimized AAC schedules and multi-year FHOPS plans.
5. Add carbon, old-growth, and wildfire scenario layers.

Batch full builds:

```bash
# Full VRI for one or more TSAs
python scripts/build_full_batch.py --only tsa-02,tsa-03 --jobs 1

# Deliberate sample for a fast pipeline check
python scripts/build_full_batch.py --only tsa-02 --vri-rows 500
```

The batch script builds VRI → FEMIC → VDYP → TIPSY → Patchworks → WS4,
then imports the compiled dataset into the portal full-instance contract.

The portal is intentionally model-agnostic: a full instance can replace a screening instance by writing the same `instance.json` contract and WS4/FHOPS paths.
