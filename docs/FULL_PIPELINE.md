# Full-pipeline pilot: TSA 01

This note records the reproducible FEMIC → VDYP → TIPSY → Patchworks → WS4 path used to create a real-inventory pilot instance. It is a **sampled full-pipeline pilot**, not a full TSA-wide run. The purpose is to prove that the portal's full tier can be regenerated from public data, not only imported from the lab archive.

## Inputs

- TSA 01 boundary from `data/catalog/tsa_boundaries.gpkg`.
- Provincial VRI 2025 and VDYP7 input from `femic/external/femic-public-data/data`.
- Proxy THLB from `fresh-community-forests/data/downloads/proxy_thlb`.
- TIPSY 4.5 source database and the lab's TIPSY manifest.
- 500 VRI stands, 12 target strata, BEC grouping by zone.

## Patch

FEMIC's Patchworks fragment export can encounter a degenerate point geometry and abort the shapefile write. Apply the local patch before building:

```bash
git -C ../femic apply ../fresh-tsa-portal/patches/femic-export-filter.patch
git -C ../femic apply ../fresh-tsa-portal/patches/femic-au-mapping.patch
```

The patch drops non-polygon/empty fragments before writing the shapefile. It does not change valid fragments.

## Commands

```bash
femic instance init --instance-root /tmp/femic-tsa01-custom --yes --no-download-bc-vri

# AOI + clipped VRI
python fresh-community-forests/scripts/prepare_vri.py \
  --instance-root /tmp/femic-tsa01-custom \
  --shared-root femic/external/femic-public-data/data

# FEMIC inventory + VDYP curves + TIPSY handoff
FEMIC_EXTERNAL_DATA_ROOT=/tmp/femic-tsa01-custom/data/external \
  femic run --instance-root /tmp/femic-tsa01-custom \
  --run-config config/run_profile.tsa01_fast.yaml --tsa 01

# Managed curves from the public TIPSY table engine
python the contract-declared FreshForge curve workflow (workflows/freshforge/model_contracts/<slug>.yaml) \
  --instance-root /tmp/femic-tsa01-custom --tsa 01 \
  --source /srv/shared-data/gep/iversen-jamie-msc-thesis/btc_install_wine/Database \
  --catalog fresh-community-forests/data/tipsy/manifest.json \
  --overrides config/species_overrides.yaml

# Post-TIPSY bundle
FEMIC_ALLOW_STALE_TIPSY_OUTPUT=1 femic tsa post-tipsy \
  --instance-root /tmp/femic-tsa01-custom \
  --run-config config/run_profile.tsa01_fast.yaml --tsa 01

# Patchworks, THLB, fragments, WS4
femic export patchworks --instance-root /tmp/femic-tsa01-custom --tsa 01 \
  --bundle-dir data/model_input_bundle --output-dir output/patchworks \
  --ifm-mode legacy_binary --ifm-threshold -1
python fresh-community-forests/scripts/prepare_thlb.py \
  --instance-root /tmp/femic-tsa01-custom \
  --gdb fresh-community-forests/data/downloads/proxy_thlb/provincial_pthlb.gdb
python fresh-community-forests/scripts/clip_fragments.py \
  --instance-root /tmp/femic-tsa01-custom
ws4 build --xml output/patchworks/forestmodel.xml \
  --fragments output/patchworks/fragments/fragments_clipped.shp \
  --out ws4/build/compiled
```

## Result

```text
VRI clip: 106,471 polygons, 1,285,625.60 ha
Patchworks export: 434 fragments, 401 curves, 12 AUs
THLB: 388,834.77 ha of 1,285,627.80 ha (30.2%), 211,385 polygons
Clipped + THLB split: 725 rows, 6,096.15 ha sampled
WS4 build: compiled dataset written
```

The sample is deliberately small: 500 VRI stands and 12 strata keep the pilot fast enough to reproduce. A full TSA run would use the full clipped VRI and a larger stratification target. The portal's 10 full archive instances are the production-scale examples; this pilot is the reproducibility proof for the build path.

## Portal import

After the full pipeline produces `ws4/build/compiled`, import it with:

```bash
python scripts/import_built_full_instance.py \
  --slug tsa-01 \
  --source-root /tmp/femic-tsa01-custom
```

The import writes the portal contract, a diagnostic full-model schedule, a
sampled block map, and a FHOPS first-period pilot.

For a batch of TSAs:

```bash
python scripts/build_full_batch.py --only tsa-02,tsa-03 --jobs 1
```

Omit `--vri-rows` for full VRI. Use `--vri-rows N` only for a deliberate sample.
By default the batch extracts VRI candidates with GDAL's C++ spatial filter on the
TSA bounding box; FEMIC then applies the exact TSA boundary during data prep.
This avoids materialising millions of provincial polygons in geopandas and makes
large northern TSAs practical.

## Proxy THLB and even-flow schedules

The consistent builds use a fast Proxy THLB split instead of the original polygon
overlay:

```bash
python scripts/prepare_thlb_fast.py --instance-root full-builds/tsa-22
python scripts/apply_thlb_fast.py --instance-root full-builds/tsa-22
ws4 build --xml full-builds/tsa-22/output/patchworks/forestmodel.xml \
  --fragments full-builds/tsa-22/output/patchworks/fragments/fragments_thlb.parquet \
  --out full-builds/tsa-22/ws4/build/compiled-thlb
python scripts/build_greedy_schedule.py \
  --dataset full-builds/tsa-22/ws4/build/compiled-thlb \
  --aac 2462800 \
  --out full-builds/tsa-22/ws4/schedules/optimized.csv
```

`prepare_thlb_fast.py` uses GDAL to extract only the TSA management unit from
the 13.4-million-polygon Proxy THLB. `apply_thlb_fast.py` rasterises fragment
ids and THLB factors on a common 20 m grid and uses `numpy.bincount` to compute
each fragment's managed fraction, avoiding a costly polygon overlay. The greedy
scheduler binary-searches the highest flat harvest that can be sustained over
ten decades, then caps the current AAC if it exceeds that level.

To run the full sequence for every local build:

```bash
python scripts/promote_thlb_optimized_batch.py --jobs 4
```

## Status

- Full WS4 instances: **37/37**.
- Proxy THLB split: **37/37** in the consistent DataLad bundle. The original archive
  instances are preserved separately.
- Optimized even-flow schedules: **37/37** — volume-paced over 100 years with a
  70% managed-inventory floor. Seven are capped; TSA 26 is the only robust cap
  at the less conservative 50% floor. See `docs/CALIBRATION.md`.
- Subalpine fir is proxied to white spruce (`BL -> SW`) instead of aspen. TSA 14,
  24, 26, 29, and 48 were rebuilt with the correction.
- Screening instances: none.
- TSA 18 required a FEMIC AU-gap fix: when an AU table carries only some SI levels,
  the middle SI rows are now assigned to the nearest allowed level.
- Required FEMIC patches are recorded in `patches/`.
