#!/usr/bin/env bash
# Seeded state-watch base case with the ending-inventory NDY stock target.
#
# Follows the documented resident-state path (docs/BASE_CASES.md,
# docs/TSA_MODEL_AUDIT_GATE.md, scripts/run_tsa07_faib_state_long.sh):
# candidate-index state-watch from the constructed oldest-first seed, then
# ws4 simulate so the normal account/target/report readers work.
#
# Usage:
#   bash fresh-tsa-portal/scripts/run_ndy_stock_state.sh 23
#   bash fresh-tsa-portal/scripts/run_ndy_stock_state.sh 29
set -euo pipefail

CODE="${1:?tsa code, e.g. 23}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "${SCRIPT_DIR}/../.." && pwd)"
INST="$ROOT/tsa-instances-consistent/tsa-$CODE"
DATASET="$INST/ws4/build/compiled-tsr"
TARGETS="$INST/ws4/targets/base_case_ndy_stock.yaml"
SEED="$INST/ws4/schedules/base_case_seed.csv"
CANDIDATE="$ROOT/.ws4-cache/tsa-$CODE/candidates.npz"
OUT="$INST/ws4/runs/base_case_ndy_stock"
SIM="$OUT/simulate"
ITERATIONS="${ITERATIONS:-1000000}"
MAX_SECONDS="${MAX_SECONDS:-3600}"

for path in "$DATASET" "$TARGETS" "$SEED" "$CANDIDATE"; do
  if [[ ! -e "$path" ]]; then
    echo "missing required input: $path" >&2
    exit 1
  fi
done

rm -rf "$OUT"
mkdir -p "$OUT" "$SIM"
export PYTHONPATH="$ROOT/ws4-public-demo"

echo "state-watch: $ITERATIONS iterations, cap ${MAX_SECONDS}s"
echo "dataset:  $DATASET"
echo "targets:  $TARGETS"
echo "seed:     $SEED"
echo "output:   $OUT"

python -m ws4.cli state-watch \
  --dataset "$DATASET" \
  --targets "$TARGETS" \
  --candidate-index "$CANDIDATE" \
  --initial-schedule "$SEED" \
  --write-seed-state "$OUT/seed-state.npz" \
  --years 200 \
  --period-width 10 \
  --iterations "$ITERATIONS" \
  --max-seconds "$MAX_SECONDS" \
  --telemetry "$OUT/telemetry.jsonl" \
  --schedule-out "$OUT/schedule.csv" \
  --summary-out "$OUT/state-watch.json" \
  --lns-weight 0.2 \
  --lns-destroy 0.1 \
  --lns-max-destroy 64

python -m ws4.cli simulate \
  --dataset "$DATASET" \
  --schedule "$OUT/schedule.csv" \
  --years 200 \
  --out "$SIM"

python -m ws4.cli report \
  --dataset "$DATASET" \
  --run "$SIM" \
  --out "$OUT" 2>/dev/null || true

python - "$OUT" <<'PY'
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

out = Path(sys.argv[1])
summary = json.loads((out / "state-watch.json").read_text())
print("state-watch:", {k: summary.get(k) for k in ("objective", "verified_objective", "exact_match", "iterations", "evaluations", "elapsed")})

accounts = out / "simulate" / "account_values.csv"
frame = pd.read_csv(accounts)
stock = frame[frame["account"] == "feature.Yield.managed.Total"].groupby("offset")["value"].sum().sort_index()
initial = float(stock.get(-1, stock.iloc[0]))
print(f"initial managed stock: {initial:,.0f} m3")
print("managed stock at period ends (NDY window is periods 11-20):")
levels = {}
for period in range(1, 21):
    offset = period * 10 - 1
    value = float(stock.get(offset, float("nan")))
    levels[period] = value
    print(f"  p{period:>2} year {offset:>3}: {value:,.0f} m3")
changes = []
for period in range(11, 21):
    prev = levels[period - 1] if period > 1 else initial
    changes.append(levels[period] - prev)
print("NDY window changes (p11..p20):", [f"{c:,.0f}" for c in changes])
print("NDY satisfied:", all(c >= -1.0 for c in changes))
print("final/initial:", f"{levels[20] / initial:.4f}")
PY
