# TSA 08 stock-NDY scenario note

- Run: `ws4/runs/base_case_ndy_stock` (state-sa, seeded from the published base case).
- Result: 471,963 iterations, objective 13.3495, exact-match verified, `flow.ndy`
  2/5 met, final/initial managed stock 0.539.
- The published profile is flat at 31.6M m³/period and carries a dominant ±5%
  even-flow band; a non-declining stock over the final five periods pulls against
  both, so the closing window is not fully satisfied within the search budget.
- Decision (2026-12-12, maintainer): leave it as is. There has been effectively no
  harvesting in the area for roughly fifteen years and the mills closed long ago, so
  the TSA contributes essentially nothing to current BC harvest levels regardless of
  its AAC; the area is a candidate for future bioenergy feedstock projects rather
  than near-term sawlog supply.
- The ending-inventory constraint is a formulation, not a gate: the scenario result
  is reported as it stands.
