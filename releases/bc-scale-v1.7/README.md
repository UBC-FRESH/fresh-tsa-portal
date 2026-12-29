# bc-scale-v1.7

Generated 2026-12-29T16:56:43+00:00 from the validated BC-scale TSA set.

## Release contents

- `release_manifest.json` — pinned instance list, git commits and file checksums.
- `validated_instances.csv` — one row per validated TSA.
- `provincial_summary.json` / `.md` — provincial rollup.
- `screening_instances.csv` — the two GBR spatial screening plans and their pinned artifacts.
- `gate_report.txt` — `make check-provenance` output.
- `SHA256SUMS` — checksums for the release files.

## Gate

- validated: **35**
- review: **0**
- screening-only: **2**
- gate passed: **True**
- stock metrics: **ws4_simulate**

## Provincial totals

- AAC: **42,757,376 m3/yr**
- AFLB: **39,125,116 ha**
- THLB: **18,180,525 ha**
- base-case target mean: **46,123,554 m3/yr**
- simulated harvest mean: **46,123,554 m3/yr**
- over-scheduled instances (>1.1x): **0**
- initial managed stock: **2,850.45M m3**
- ending managed stock: **3,042.14M m3**

## Verify

```bash
python scripts/verify_bc_scale_release.py --release releases/bc-scale-v1.7
```

The verifier re-checks the gate report, counts, feasibility flags, instance
file checksums and the release `SHA256SUMS`.

## Screening-only GBR instances

The two Great Bear Rainforest instances are included as screening-only
spatial THLB plans. They are pinned in `screening_instances.csv` with
plan/route/geometry checksums and are excluded from the validated totals.

| TSA | Name | AAC m3/yr | THLB ha | Blocks | 10-year m3 | Objective CAD |
|---|---|---:|---:|---:|---:|---:|
| 46 | GBR North | 803,000 | 176,670 | 169,554 | 8.03M | 541,419,977 |
| 47 | GBR South | 830,500 | 182,721 | 73,659 | 8.30M | 386,189,462 |

## Limits

- The models are 200-year base-case reproductions, not AAC determinations.
- TSA 46 and 47 are Great Bear Rainforest screening models and are outside
  the TSR base-case gate.
- Validated stock metrics are simulated from the pinned base-case datasets
  and schedules; the release records the source in `stock_source`.
- Ending stock is a release metric, not a binding TSR stock-floor constraint.
- 0 instances over-schedule by more than 1.1x
  because the published level targets are minimum-only. The release reports the
  target-satisfying volume and the simulated harvest separately; tightening the
  even-flow band is a v2 item.
