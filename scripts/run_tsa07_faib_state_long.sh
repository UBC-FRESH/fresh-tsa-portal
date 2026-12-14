#!/usr/bin/env bash
# TSA 07 FAIB/VRI + true-BTC curve state-watch run.
#
# This is the same parameter set as the earlier 180-second test, but:
#   - 10,000,000 iterations
#   - no --max-seconds cap
#   - writes to a new run directory so the old test is preserved
#
# Run:
#   bash fresh-tsa-portal/scripts/run_tsa07_faib_state_long.sh
#
# Stop with Ctrl-C. The final state-watch frame and the post-run report show
# harvest targets, achieved harvest, even-flow deviation, and growing stock.

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT="$(cd "${SCRIPT_DIR}/../.." && pwd)"
DATASET="$ROOT/fresh-tsa-portal/full-builds/tsa-07/ws4/build/compiled-faib-thlb-v2"
TARGETS="$ROOT/tsa-instances-consistent/tsa-07/ws4/targets/base_case.yaml"
SEED="$ROOT/fresh-tsa-portal/full-builds/tsa-07/schedules/base_case_seed_faib.csv"
CANDIDATE="$ROOT/.ws4-cache/tsa-07/candidates-faib.npz"
OUT="$ROOT/fresh-tsa-portal/full-builds/tsa-07/ws4/runs/base_case_state_faib_long"
SIM="$OUT/simulate"
SEED_STATE="$ROOT/.ws4-cache/tsa-07/seed-state-faib.npz"

for path in "$DATASET" "$TARGETS" "$SEED" "$CANDIDATE"; do
  if [[ ! -e "$path" ]]; then
    echo "missing required input: $path" >&2
    exit 1
  fi
done

if [[ ! -f "$SEED_STATE" ]]; then
  OLD_SEED_STATE="$ROOT/fresh-tsa-portal/full-builds/tsa-07/ws4/runs/base_case_state_faib/seed-state.npz"
  if [[ -f "$OLD_SEED_STATE" ]]; then
    mkdir -p "$(dirname "$SEED_STATE")"
    cp "$OLD_SEED_STATE" "$SEED_STATE"
  fi
fi

rm -rf "$OUT"
mkdir -p "$OUT" "$SIM"
export PYTHONPATH="$ROOT/ws4-public-demo"

SEED_ARGS=()
if [[ -f "$SEED_STATE" ]]; then
  SEED_ARGS=(--seed-state "$SEED_STATE")
else
  SEED_ARGS=(--write-seed-state "$OUT/seed-state.npz")
fi

echo "state-watch: 10,000,000 iterations, no wall-clock cap"
echo "dataset:  $DATASET"
echo "targets:  $TARGETS"
echo "seed:     $SEED"
echo "output:   $OUT"

python -m ws4.cli state-watch \
  --dataset "$DATASET" \
  --targets "$TARGETS" \
  --iterations 10000000 \
  --years 200 \
  --period-width 10 \
  --telemetry "$OUT/telemetry.jsonl" \
  --schedule-out "$OUT/schedule.csv" \
  --summary-out "$OUT/state-watch.json" \
  --lns-weight 0.2 \
  --lns-destroy 0.1 \
  --lns-max-destroy 64 \
  --candidate-index "$CANDIDATE" \
  --initial-schedule "$SEED" \
  "${SEED_ARGS[@]}"

python -m ws4.cli simulate \
  --dataset "$DATASET" \
  --schedule "$OUT/schedule.csv" \
  --years 200 \
  --out "$SIM"

python - "$OUT" "$TARGETS" <<'PY'
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd
import yaml

out = Path(sys.argv[1])
targets_path = Path(sys.argv[2])
accounts = out / "simulate" / "account_values.csv"
state_summary = json.loads((out / "state-watch.json").read_text())
targets = (yaml.safe_load(targets_path.read_text()) or {}).get("targets", [])

frame = pd.read_csv(accounts)
harvest = (
    frame[frame["account"] == "product.HarvestedVolume.managed.Total.CC"]
    .groupby("offset")["value"]
    .sum()
)
periods = []
for index in range(20):
    start = index * 10
    achieved = float(harvest.reindex(range(start, start + 10)).fillna(0).sum())
    periods.append(achieved)

levels = {
    int(t["period"]): float(t["minimum"])
    for t in targets
    if t.get("account") == "product.HarvestedVolume.managed.Total.CC"
    and not t.get("flow")
}
flow = next(
    (
        t
        for t in targets
        if t.get("account") == "product.HarvestedVolume.managed.Total.CC"
        and t.get("flow") == "even"
    ),
    None,
)
reference_period = int(flow.get("flow_reference_period", 1)) if flow else 1
reference = periods[reference_period - 1] if periods else 0.0
band = float(flow.get("maximum", 0.0)) if flow else 0.0

print("\nHARVEST TARGETS AND EVEN FLOW")
print(
    f"{'period':>6} {'years':>9} {'target m3':>14} {'achieved m3':>14} "
    f"{'delta %':>9} {'flow dev %':>11} {'band':>7}"
)
for index, achieved in enumerate(periods, start=1):
    target = levels.get(index)
    delta = 100.0 * (achieved / target - 1.0) if target else float("nan")
    deviation = 100.0 * (achieved / reference - 1.0) if reference else float("nan")
    right = "yes" if abs(deviation) <= band + 1e-9 else "NO"
    print(
        f"{index:>6} {(index - 1) * 10:>4}-{index * 10 - 1:<4} "
        f"{target if target is not None else float('nan'):>14,.0f} "
        f"{achieved:>14,.0f} {delta:>9.2f} {deviation:>11.2f} {right:>7}"
    )

total_target = sum(levels.values())
total_achieved = sum(periods)
print(
    f"{'total':>6} {'':>9} {total_target:>14,.0f} {total_achieved:>14,.0f} "
    f"{100.0 * (total_achieved / total_target - 1.0):>9.2f}"
)
print(
    f"state-watch objective={state_summary.get('objective')} "
    f"verified={state_summary.get('verified_objective')} "
    f"exact={state_summary.get('exact_match')} "
    f"iterations={state_summary.get('iterations')}"
)

print("\nGROWING STOCK")
stock_accounts = {
    "managed": "feature.Yield.managed.Total",
    "unmanaged": "feature.Yield.unmanaged.Total",
}
stock = {}
for label, account in stock_accounts.items():
    values = frame[frame["account"] == account].groupby("offset")["value"].sum()
    if not values.empty:
        stock[label] = values

if stock:
    combined = sum(series.reindex(range(-1, 200)).fillna(0.0) for series in stock.values())
    initial = float(combined.get(-1, 0.0))
    final = float(combined.get(199, 0.0))
    print(f"initial total: {initial:,.0f} m3")
    print(f"final total:   {final:,.0f} m3")
    print(f"ratio:         {final / initial if initial else float('nan'):.6f}")
    print("\nstock by decade (end of period):")
    for index in range(1, 21):
        offset = index * 10 - 1
        print(f"  {index:>2}  {float(combined.get(offset, 0.0)):>16,.0f} m3")
else:
    print("no managed/unmanaged growing-stock accounts found")
PY
