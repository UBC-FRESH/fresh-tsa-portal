# bc-scale-v1.1

Generated 2026-12-01T17:50:02+00:00 from the validated BC-scale TSA set.

## Release contents

- `release_manifest.json` — pinned instance list, git commits and file checksums.
- `validated_instances.csv` — one row per validated TSA.
- `provincial_summary.json` / `.md` — provincial rollup.
- `gate_report.txt` — `make check-provenance` output.
- `SHA256SUMS` — checksums for the release files.

## Gate

- validated: **35**
- review: **0**
- screening-only: **2**
- gate passed: **True**

## Provincial totals

- AAC: **42,738,644 m3/yr**
- AFLB: **41,797,007 ha**
- THLB: **18,441,507 ha**
- base-case target mean: **46,476,632 m3/yr**
- simulated harvest mean: **46,476,885 m3/yr**
- over-scheduled instances (>1.1x): **0**
- initial managed stock: **4,657.07M m3**
- ending managed stock: **5,060.82M m3**

## Verify

```bash
python scripts/verify_bc_scale_release.py --release releases/bc-scale-v1.1
```

The verifier re-checks the gate report, counts, feasibility flags, instance
file checksums and the release `SHA256SUMS`.

## Limits

- The models are 200-year base-case reproductions, not AAC determinations.
- TSA 46 and 47 are Great Bear Rainforest screening models and are outside
  the TSR base-case gate.
- Ending stock is simulated from each instance's base-case schedule; it is
  a release metric, not yet a binding TSR stock-floor constraint for every TSA.
- 0 instances over-schedule by more than 1.1x
  because the published level targets are minimum-only. The release reports the
  target-satisfying volume and the simulated harvest separately; tightening the
  even-flow band is a v2 item.
