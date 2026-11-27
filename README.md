# BC Open Wood Supply Portal

A public, reproducible screening portal for all **37 current timber supply areas (TSAs)** in British Columbia.

Each TSA gets:

- a real TSA boundary from the provincial `FADM_TSA` layer;
- a catalog row with the current Chief Forester AAC and effective date;
- a spatially explicit WS4 screening instance built on a clipped grid of the TSA;
- a FHOPS operational scenario and heuristic solution for the first period;
- a portal page with maps, volume summaries, model files, and explicit limits.

This is a **screening prototype**, not a calibrated TSA timber supply analysis. The screening instances use a generic public yield curve and a deterministic age mosaic. They are designed to prove the BC-scale portal, data contracts, and WS4/FHOPS plumbing. Full FEMIC/VDYP/TIPSY builds can replace any screening instance without changing the portal.

![Portal catalog](docs/screenshots/index.png)

## Status

- Catalog: **37/37** current TSAs.
- Provinces AAC represented: **44,372,144 m³/yr**.
- Model instances: **37/37** screening WS4 + FHOPS builds.
- Portal: FastAPI app with a province map, searchable catalog, and per-TSA pages.
- Routes: `/`, `/tsa/<slug>`, `/about`, `/api/catalog`, `/api/health`, `/docs`.
- Maturity: screening. Do not use for AAC decisions, operational planning, or carbon claims.

## Requirements

- Python 3.11+
- `pandoc` is not needed here; this is a FastAPI portal.
- `ws4` and `fhops` CLIs on `PATH` for the build.
- `geopandas`, `shapely`, `pandas`, `fastapi`, `uvicorn`, `jinja2`, `pyyaml` (installed by `pip install -e ".[dev]"`).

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

# 3. Verify all 37 instances and portal routes
python scripts/verify.py

# 4. Run the automated tests
python -m pytest -q

# 5. Serve the portal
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
- **Yield curve:** generic screening curve, not a local VDYP/TIPSY estimate.
- **Spatial units:** generated grid cells clipped to each TSA boundary. Gross TSA area is the dissolved FADM_TSA polygon area and may exceed BC's land area because it includes water and administrative extent.

## Model contract

Each `instances/tsa-XX/` contains:

```text
instance.json
ws4/
  recipe.xml
  fragments.csv
  fragments.geojson
  build/compiled/          # WS4 canonical dataset
  schedules/screening.csv
  runs/screening/          # WS4 simulation outputs
fhops/
  scenario.yaml
  data/*.csv
  heur_solution.csv
  summary.json
```

The WS4 dataset is built with `ws4 build`, validated with `ws4 validate`, and simulated with `ws4 simulate`. The FHOPS scenario is validated and solved with `fhops validate` and `fhops solve-heur`.

## Limitations

- The screening yield curve is generic and is not a local growth-and-yield model.
- The age mosaic is deterministic and synthetic; it is not VRI.
- The screening schedule is a volume-paced baseline, not an optimized AAC plan.
- The FHOPS scenario is a first-period integration pilot, not a production operating plan.
- TFLs are out of scope; this portal covers the 37 TSAs.

## Roadmap to full instances

1. Replace the screening grid with clipped VRI and FEMIC inventory for one TSA.
2. Run VDYP/TIPSY and the WS4 compile pipeline.
3. Compare screening vs full WS4 outputs.
4. Roll the full build across all 37 TSAs.
5. Add carbon, old-growth, and wildfire scenario layers.

Lab-side FEMIC/WS4 work already exists for TSA 08, 16, 24, 27, 29, 40, 41, 46, 47, and 48. Those are the first candidates for promotion from screening to full instances.

The portal is intentionally model-agnostic: a full instance can replace a screening instance by writing the same `instance.json` contract and WS4/FHOPS paths.
