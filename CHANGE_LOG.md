# Change Log

Newest entries last. Each milestone gets a dated entry.

## 2026-12-13

- Added the workflow planning surfaces: `AGENTS.md`, `ROADMAP.md`, and this
  changelog. The roadmap carries P1 (instances repository hygiene, complete),
  P2 (constraint-payload acquisition, active), and P3 (release and workflow
  housekeeping, planned). Parent issues stay `TBD` until the repository has a
  remote.
- Committed the session's instance artifacts in `tsa-instances-consistent` as
  `47ffab3`: the stock-NDY targets and runs for all 37 TSAs, the lane artifacts
  and repaired bundles for TSA 12/13/41/43, the rebuilt base cases, and the
  repaired compiled curves. Pre-existing uncommitted work was left untouched.
- Added `scripts/build_constraint_payload_queue.py` and the derived
  `docs/CONSTRAINT_PAYLOADS.md`: 304 deferred spatial constraints across 214
  required layers, with the TSAs waiting for each.
- The BatchTIPSY lane in this repository is a thin driver over `fresh_tipsy.btc`;
  the lane rules, the FreshForge provider, and the workflow document live in
  `fresh-tipsy` (phase 7, merged as `44db886`).
