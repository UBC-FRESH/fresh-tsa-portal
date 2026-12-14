#!/usr/bin/env bash
# Rebuild the TSA 07 model with:
#   - the real VRI age 1-29 THLB cohort that the legacy checkpoint filter dropped
#   - the Golden TSR existing-managed (500-series) AUs
#   - the TSR minimum operability ages
#   - natural-origin yields on natural curves
#
# Run from anywhere; paths are resolved from this script.
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PORTAL_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
INSTANCE_ROOT="${INSTANCE_ROOT:-${PORTAL_ROOT}/full-builds/tsa-07}"
PYTHON="${PYTHON:-python3}"
WORKSPACE="$(cd "${PORTAL_ROOT}/.." && pwd)"
THLB="${THLB:-${WORKSPACE}/spatial-thlb/tsa07/tsa07_thlb.gdb}"
THLB_LAYER="${THLB_LAYER:-tsa07_thlb}"

cd "${INSTANCE_ROOT}"

echo "[1/7] reconstructing the VRI age 1-29 THLB cohort"
"${PYTHON}" "${SCRIPT_DIR}/reconstruct_tsa07_young_thlb.py" \
  --instance-root "${INSTANCE_ROOT}" \
  --checkpoint data/vri_vclr1p_checkpoint7.feather \
  --thlb "${THLB}" \
  --out data/vri_vclr1p_checkpoint7_em_young.feather

echo "[2/7] adding 500-series AUs and reassigning the existing-managed VRI cohort"
"${PYTHON}" "${SCRIPT_DIR}/prepare_tsa07_existing_managed.py" \
  --instance-root "${INSTANCE_ROOT}" \
  --checkpoint data/vri_vclr1p_checkpoint7_em_young.feather \
  --checkpoint-out data/vri_vclr1p_checkpoint7_em_young2.feather

echo "[3/7] exporting Patchworks XML and fragments"
rm -rf output/patchworks_em_young
FEMIC_EXTERNAL_DATA_ROOT="${INSTANCE_ROOT}/data/external" \
  femic export patchworks \
    --instance-root "${INSTANCE_ROOT}" \
    --tsa 07 \
    --bundle-dir data/model_input_bundle_em \
    --checkpoint data/vri_vclr1p_checkpoint7_em_young2.feather \
    --output-dir output/patchworks_em_young \
    --ifm-mode legacy_binary \
    --ifm-threshold -1

echo "[4/7] applying TSR minimum operability ages and existing-managed AU transitions"
"${PYTHON}" "${SCRIPT_DIR}/fix_tsa07_existing_managed_xml.py" \
  --input output/patchworks_em_young/forestmodel.xml \
  --output output/patchworks_em_young/forestmodel_fixed.xml

echo "[5/7] applying the FAIB TSA 07 THLB overlay"
"${PYTHON}" "${SCRIPT_DIR}/apply_faib_thlb.py" \
  --instance-root "${INSTANCE_ROOT}" \
  --thlb "${THLB}" \
  --thlb-layer "${THLB_LAYER}" \
  --fragments output/patchworks_em_young/fragments/fragments.shp \
  --out output/patchworks_em_young/fragments/fragments_faib_thlb.parquet \
  --target-aflb-ha 432677 \
  --target-thlb-ha 141530

echo "[6/7] compiling the WS4 dataset"
rm -rf ws4/build/compiled-faib-thlb-em-young
ws4 build \
  --xml output/patchworks_em_young/forestmodel_fixed.xml \
  --fragments output/patchworks_em_young/fragments/fragments_faib_thlb.parquet \
  --out ws4/build/compiled-faib-thlb-em-young

echo "[7/7] dataset summary"
"${PYTHON}" - <<'PY'
import pandas as pd
from pathlib import Path

root = Path("ws4/build/compiled-faib-thlb-em-young")
blocks = pd.read_parquet(root / "blocks.parquet")
tracks = pd.read_parquet(root / "tracks.parquet")
treatments = pd.read_parquet(root / "treatments.parquet")
managed = tracks[tracks["name"].str.contains("IFM(managed)", regex=False)]
area = blocks[blocks["track_id"].isin(set(managed["track_id"]))].area_ha.sum()
print(f"blocks: {len(blocks):,}  AFLB: {blocks.area_ha.sum():,.0f} ha  managed: {area:,.0f} ha")
print("age 1-29 managed blocks:", int((blocks["offset"] < 30).sum()))
em = treatments.merge(tracks[["track_id", "name"]], on="track_id")
em = em[em["name"].str.contains(r"AU\(71500", regex=True)]
print("existing-managed AUs:")
print(
    em.groupby(em["name"].str.extract(r"AU\((\d+)\)", expand=False))
    .agg(min_age=("begin", "min"), max_age=("end", "max"))
    .to_string()
)
PY

echo "done: ${INSTANCE_ROOT}/ws4/build/compiled-faib-thlb-em-young"
