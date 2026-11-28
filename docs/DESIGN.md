# Design: BC Open Wood Supply Portal

## Goal

Give every current BC timber supply area a public, reproducible WS4 + FHOPS model instance and a shared portal, so the 45 million m³/yr supply question can be examined TSA by TSA instead of as a single provincial number.

## Scope

- **In scope:** all 37 current TSAs, current AAC values, real TSA boundaries, WS4 screening instances, FHOPS first-period pilots, portal catalog and pages.
- **Out of scope for v0:** TFLs, VRI/FEMIC calibration, VDYP/TIPSY local curves, optimized AAC plans, carbon accounting, old-growth scenarios, operational deployment.

## Architecture

```text
config/tsa_aac.csv
        │
        ▼
build_catalog.py ──► data/catalog/tsa_catalog.json
        │             data/catalog/tsa_boundaries.geojson
        │             data/catalog/tsa_boundaries.gpkg
        ▼
build_screening_instance.py (one TSA)
        │
        ├─ grid clipped to FADM_TSA boundary
        ├─ deterministic age mosaic
        ├─ generic yield curve + WS4 recipe
        ├─ ws4 build / validate / simulate
        └─ fhops validate / solve-heur
        ▼
instances/tsa-XX/instance.json
        │
        ▼
portal/app.py ──► FastAPI + Jinja + Leaflet
```

## Catalog contract

`data/catalog/tsa_catalog.json` is the source of truth for the portal. Each row has:

- `tsa_code` (zero-padded string), `slug`, `tsa_name`, `region`;
- `aac_m3`, `effective_date`, `source_url`;
- `area_ha`, `centroid_lon`, `centroid_lat`;
- `model_status`, `model_note`.

The catalog build fails if it does not find exactly 37 TSAs or if the AAC sum is not **44,372,144 m³/yr**.

## Instance contract

`instances/tsa-XX/instance.json` is the model-agnostic contract. All 37 instances now use the full tier; every instance writes the same WS4/FHOPS fields and paths.

Required artifacts:

```text
instance.json
ws4/recipe.xml
ws4/fragments.csv
ws4/fragments.geojson
ws4/build/compiled/manifest.json
ws4/schedules/screening.csv
ws4/runs/screening/account_values.csv
ws4/summary.json
fhops/scenario.yaml
fhops/heur_solution.csv
fhops/summary.json
```

The portal only depends on `instance.json`, `ws4/summary.json`, `ws4/fragments.geojson`, and the downloadable files. It does not import WS4 or FHOPS at runtime.

## Screening model

1. Load the real TSA boundary in EPSG:3005.
2. Build a square grid over the bounding box and intersect it with the boundary (target ~160 cells; the clipped result is typically ~180 blocks).
3. Keep cells with at least 15% of the nominal cell area.
4. Assign ages from a deterministic spatial hash over `(40, 60, 80, 100, 120, 140)`.
5. Write `fragments.csv` and `fragments.geojson`.
6. Build a WS4 recipe with generic natural and managed curves and a CC treatment.
7. Compile and validate the WS4 dataset.
8. Sort blocks oldest-first and pace the cumulative volume at the current AAC over 100 years.
9. Simulate the schedule in WS4.
10. Build a FHOPS first-period pilot from the first blocks and solve it with the heuristic.

## Why screening first

The hard part of a BC-scale portal is not one model. It is the **repeatable contract** across 37 jurisdictions, the catalog, the build orchestration, the file layout, the portal, and the provenance. The screening tier proves all of that in one pass. Full FEMIC/VRI/VDYP/TIPSY builds can then replace instances one at a time, with the portal unchanged.

## Full-instance promotion

`scripts/promote_full_instances.py` imports the remaining lab-archive WS4 datasets for TSA 08, 16, 27, 40, 41, 46, and 47. TSA 24, 29, and 48 were rebuilt from full VRI during the calibration pass. `scripts/build_full_batch.py` builds new full-scale VRI instances. `scripts/promote_thlb_optimized_batch.py` then applies the fast Proxy THLB split and builds an even-flow schedule for all consistent instances.

For each full instance it:

- points `ws4/build/compiled-full` at the local or archive dataset;
- runs a volume-paced even-flow schedule over 100 years, capped when the current AAC exceeds modelled capacity;
- extracts standing volume, harvested volume, and harvest events;
- writes a 5,000-feature sampled block map;
- builds a FHOPS first-period pilot from the full block table;
- writes the same `instance.json` contract, with `model_status: "full"`.

The full-tier harvest series is an **even-flow schedule**, not a spatial optimization or AAC decision. The 37-instance consistent bundle uses the Proxy THLB; the original archive instances are preserved separately. See `docs/FULL_PIPELINE.md` for the build path and `docs/QA.md` for flags.

## Maturity ladder

| Tier | Inventory | Yield | Schedule | FHOPS | Status |
|---|---|---|---|---|---|
| 0 | none | generic | volume-paced | pilot | 0 screening instances |
| 1 | full VRI | VDYP + TIPSY | even-flow at AAC | pilot | 37 consistent builds with Proxy THLB |
| 2 | FEMIC | VDYP + TIPSY | even-flow at AAC | pilot | 37 full; 7 capped at 70% floor |
| 3 | FEMIC + TSR | local + scenarios | optimized spatial AAC | multi-year | future work |

## Failure modes

- Grid cells can be large in huge TSAs; the model is a screening mosaic, not a stand map.
- Generic curves can misstate local volume; do not use for AAC.
- The schedule is volume-paced even-flow, not a spatially optimized opening plan.
- FHOPS is a 120,000 m³ planning slice, not full TSA capacity.
- AAC values are current as of the catalog build and must be rechecked before use.

## Deployment

- Local: `./scripts/run_portal.sh` on port 8794.
- Public: FastAPI behind the lab reverse proxy, read-only, no uploads, no accounts.
- Build artifacts are file-based and reproducible from `make catalog && make instances`.
