#!/usr/bin/env bash
# Rebuild the TSA 07 model with the Golden TSR existing-managed (500-series) AUs,
# the TSR minimum operability ages, and natural-origin yields on natural curves.
#
# Run from anywhere; paths are resolved from this script.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PORTAL_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
INSTANCE_ROOT="${INSTANCE_ROOT:-${PORTAL_ROOT}/full-builds/tsa-07}"
PYTHON="${PYTHON:-/home/gep/.venv/bin/python}"
THLB="${THLB:-/srv/shared-data/gep/ws4/spatial-thlb/tsa07/tsa07_thlb.gdb}"
THLB_LAYER="${THLB_LAYER:-tsa07_thlb}"

cd "${INSTANCE_ROOT}"

echo "[1/6] adding 500-series AUs and reassigning the existing-managed VRI cohort"
"${PYTHON}" "${SCRIPT_DIR}/prepare_tsa07_existing_managed.py" \
  --instance-root "${INSTANCE_ROOT}"

echo "[2/6] exporting Patchworks XML and fragments"
rm -rf output/patchworks_em
FEMIC_EXTERNAL_DATA_ROOT="${INSTANCE_ROOT}/data/external" \
  femic export patchworks \
    --instance-root "${INSTANCE_ROOT}" \
    --tsa 07 \
    --bundle-dir data/model_input_bundle_em \
    --checkpoint data/vri_vclr1p_checkpoint7_em.feather \
    --output-dir output/patchworks_em \
    --ifm-mode legacy_binary \
    --ifm-threshold -1

echo "[3/6] applying TSR minimum operability ages and existing-managed AU transitions"
"${PYTHON}" "${SCRIPT_DIR}/fix_tsa07_existing_managed_xml.py" \
  --input output/patchworks_em/forestmodel.xml \
  --output output/patchworks_em/forestmodel_fixed.xml

echo "[4/6] applying the FAIB TSA 07 THLB overlay"
"${PYTHON}" "${SCRIPT_DIR}/apply_faib_thlb.py" \
  --instance-root "${INSTANCE_ROOT}" \
  --thlb "${THLB}" \
  --thlb-layer "${THLB_LAYER}" \
  --fragments output/patchworks_em/fragments/fragments.shp \
  --out output/patchworks_em/fragments/fragments_faib_thlb.parquet \
  --target-aflb-ha 432677 \
  --target-thlb-ha 141530

echo "[5/6] compiling the WS4 dataset"
rm -rf ws4/build/compiled-faib-thlb-em
ws4 build \
  --xml output/patchworks_em/forestmodel_fixed.xml \
  --fragments output/patchworks_em/fragments/fragments_faib_thlb.parquet \
  --out ws4/build/compiled-faib-thlb-em

echo "[6/6] dataset summary"
"${PYTHON}" - <<'PY'
import pandas as pd
from pathlib import Path

root = Path("ws4/build/compiled-faib-thlb-em")
blocks = pd.read_parquet(root / "blocks.parquet")
tracks = pd.read_parquet(root / "tracks.parquet")
treatments = pd.read_parquet(root / "treatments.parquet")
managed = tracks[tracks["name"].str.contains("IFM(managed)", regex=False)]
area = blocks[blocks["track_id"].isin(set(managed["track_id"]))].area_ha.sum()
print(f"blocks: {len(blocks):,}  AFLB: {blocks.area_ha.sum():,.0f} ha  managed: {area:,.0f} ha")
em = treatments.merge(tracks[["track_id", "name"]], on="track_id")
em = em[em["name"].str.contains(r"AU\(71500", regex=True)]
print("existing-managed AUs:")
print(
    em.groupby(em["name"].str.extract(r"AU\((\d+)\)", expand=False))
    .agg(min_age=("begin", "min"), max_age=("end", "max"))
    .to_string()
)
PY

echo "done: ${INSTANCE_ROOT}/ws4/build/compiled-faib-thlb-em"
