# Phase 19 `targets_short` dispositions

Date: 2026-12-27

Method: resident `ws4-public-demo` `state-watch` simulated annealer from the explicit seed schedule via the FreshForge scenario-solve workflow, against each instance's published base-case target YAML. Simulated totals and period reports were verified for exact replay. `targets_short` is a solver outcome under the stated iteration/time budget, not a proof of infeasibility; the legacy TIPSY bridge was never restored.

The six rebuilt TSR-regeneration lanes (TSA 02, 04, 17, 22, 25, 30) were re-solved after `scripts/sync_compiled_curves.py` was corrected to refresh the curve-derived CC minimum harvest ages alongside the compiled curves; all six now meet their active targets and are no longer listed here.

A continuation of the state-watch search from each remaining solved schedule (300,000 iterations, 900 s budget) was run and recorded in each provenance manifest under `solver_continuation`. It did not meet the remaining targets; continuation results are shown below.

| TSA | Solver result | Simulated / target m3 | Targets met | Min ratio | Model MAI vs target avg (m3/ha/yr) | Continuation objective | Required disposition |
|---|---|---:|---:|---:|---:|---:|---|
| tsa-10 | `targets_short` | 64,579,776 / 80,237,060 | 19/39 | 0.4600 | 3.995 vs 4.964 | 3.7657 | TSR target/AAC plus rebuilt-landbase/curve decision |
| tsa-14 | `targets_short` | 148,210,378 / 157,750,000 | 16/20 | 0.5298 | 2.04 vs 2.172 | 1.0696 | TSR target/AAC plus rebuilt-landbase/curve decision |
| tsa-15 | `targets_short` | 23,470,473 / 31,135,900 | 10/20 | 0.7156 | 1.44 vs 1.91 | 2.3284 | TSR target/landbase/curve decision on 2023 100-year profile |
| tsa-20 | `targets_short` | 364,183,882 / 373,225,000 | 17/20 | 0.6612 | 2.806 vs 2.876 | 0.4642 | solver continuation or TSR target/landbase review |
| tsa-27 | `targets_short` | 37,458,106 / 42,388,000 | 13/20 | 0.4217 | 3.542 vs 4.119 | 2.0700 | TSR target/AAC plus landbase/curve decision |
| tsa-31 | `targets_short` | 113,434,681 / 113,520,000 | 32/39 | 0.9920 | 6.089 vs 6.094 | 0.0228 | solver continuation or target-tolerance decision |
| tsa-38 | `targets_short` | 75,706,905 / 79,100,000 | 16/20 | 0.6386 | 6.953 vs 7.264 | 0.8528 | TSR target/AAC plus landbase/curve decision |
| tsa-43 | `targets_short` | 93,798,049 / 95,689,660 | 16/20 | 0.7667 | 2.479 vs 2.529 | 0.5226 | TSR target/AAC plus landbase/curve decision |

## Per-TSA notes

### tsa-10

- Published profile: 80,237,060 m3 over the 200-year horizon (source in `ws4/targets/base_case_source.json`; THLB 80,820 ha).
- Full budget result: objective 3.77534, 19/39 active targets met, min period ratio 0.460018, max period ratio 0.994573, 658,582 iterations in 1800 s; exact replay True.
- Continuation: objective 3.76572, 19/39 targets met, min ratio 0.429073, 300,000 iterations in 215 s; still `targets_short`.
- Disposition: Resident state-watch scenario solve from the explicit seed did not meet all active published targets within its budget (objective 3.77534, 19/39 met, min period ratio 0.460018). This is targets_short, not a proof of infeasibility; no bridge fallback. Required decision: TSR target/AAC and rebuilt-landbase/curve review. All 20 level targets remain below minimum; model MAI 3.995 vs target profile average 4.964 m3/ha/yr on 80,820 ha THLB. Continuation from the solved schedule did not meet targets.

### tsa-14

- Published profile: 157,750,000 m3 over the 200-year horizon (source in `ws4/targets/base_case_source.json`; THLB 363,194 ha).
- Full budget result: objective 1.06956, 16/20 active targets met, min period ratio 0.529800, max period ratio 1.002436, 653,696 iterations in 1808 s; exact replay True.
- Continuation: objective 1.06956, 16/20 targets met, min ratio 0.529800, 300,000 iterations in 319 s; still `targets_short`.
- Disposition: Resident state-watch scenario solve from the explicit seed did not meet all active published targets within its budget (objective 1.06956, 16/20 met, min period ratio 0.529800). This is targets_short, not a proof of infeasibility; no bridge fallback. Required decision: TSR target/AAC and rebuilt-landbase/curve review. Periods 11-14 remain short; model MAI 2.040 vs target profile average 2.172 m3/ha/yr (long-run 900,000 m3/yr on 363,194 ha THLB). Continuation from the solved schedule did not meet targets.

### tsa-15

- Published profile: 31,135,900 m3 over the 100-year horizon (source in `ws4/targets/base_case_source.json`; THLB 163,040 ha).
- Full budget result: objective 2.46193, 10/20 active targets met, min period ratio 0.715607, max period ratio 0.790672, 100,000 iterations in 259 s; exact replay True.
- Continuation: objective 2.32837, 10/20 targets met, min ratio 0.732541, 300,000 iterations in 595 s; still `targets_short`.
- Disposition: Resident state-watch scenario solve from the explicit seed did not meet all active published targets within its budget (objective 2.46193, 10/20 met, min period ratio 0.715607). This is targets_short, not a proof of infeasibility; no bridge fallback. Required decision: TSR target and rebuilt-landbase/curve review for the published 2023 100-year profile. All 10 level decades remain short; model MAI 1.44 vs target profile 1.91 m3/ha/yr on 163,040 ha THLB. Continuation from the solved schedule improved the objective slightly but remained short.

### tsa-20

- Published profile: 373,225,000 m3 over the 200-year horizon (source in `ws4/targets/base_case_source.json`; THLB 648,956 ha).
- Full budget result: objective 0.46419, 17/20 active targets met, min period ratio 0.661204, max period ratio 1.000588, 704,103 iterations in 1808 s; exact replay True.
- Continuation: objective 0.46419, 17/20 targets met, min ratio 0.661204, 300,000 iterations in 231 s; still `targets_short`.
- Disposition: Resident state-watch scenario solve from the explicit seed did not meet all active published targets within its budget (objective 0.464191, 17/20 met, min period ratio 0.661204). This is targets_short, not a proof of infeasibility; no bridge fallback. Required decision: solver/target review. Periods 10, 11 and 20 remain short; model MAI 2.806 vs target profile average 2.876 m3/ha/yr. Continuation from the solved schedule did not meet targets.

### tsa-27

- Published profile: 42,388,000 m3 over the 200-year horizon (source in `ws4/targets/base_case_source.json`; THLB 51,454 ha).
- Full budget result: objective 2.07003, 13/20 active targets met, min period ratio 0.421685, max period ratio 1.006158, 1,000,000 iterations in 369 s; exact replay True.
- Continuation: objective 2.07003, 13/20 targets met, min ratio 0.421685, 300,000 iterations in 98 s; still `targets_short`.
- Disposition: Resident state-watch scenario solve from the explicit seed did not meet all active published targets within its budget (objective 2.07003, 13/20 met, min period ratio 0.421685). This is targets_short, not a proof of infeasibility; no bridge fallback. Required decision: TSR target/AAC and landbase/curve review. Periods 12-16, 19 and 20 remain short; model MAI 3.542 vs target profile average 4.119 m3/ha/yr on 51,454 ha THLB. Continuation from the solved schedule did not meet targets.

### tsa-31

- Published profile: 113,520,000 m3 over the 200-year horizon (source in `ws4/targets/base_case_source.json`; THLB 93,144 ha).
- Full budget result: objective 0.02282, 32/39 active targets met, min period ratio 0.991978, max period ratio 1.002955, 1,000,000 iterations in 1429 s; exact replay True.
- Continuation: objective 0.02282, 32/39 targets met, min ratio 0.991978, 300,000 iterations in 187 s; still `targets_short`.
- Disposition: Resident state-watch scenario solve from the explicit seed did not meet all active published targets within its budget (objective 0.0228218, 32/39 met, min period ratio 0.991978). This is targets_short, not a proof of infeasibility; no bridge fallback. Required decision: solver continuation or target-tolerance decision. Total is within 0.08% of the published profile and min period ratio is 0.9920; 7 level targets are short by at most 0.8%. Continuation from the solved schedule did not close the remaining gap.

### tsa-38

- Published profile: 79,100,000 m3 over the 200-year horizon (source in `ws4/targets/base_case_source.json`; THLB 54,444 ha).
- Full budget result: objective 0.85276, 16/20 active targets met, min period ratio 0.638619, max period ratio 1.000504, 723,091 iterations in 1807 s; exact replay True.
- Continuation: objective 0.85276, 16/20 targets met, min ratio 0.638619, 300,000 iterations in 248 s; still `targets_short`.
- Disposition: Resident state-watch scenario solve from the explicit seed did not meet all active published targets within its budget (objective 0.852757, 16/20 met, min period ratio 0.638619). This is targets_short, not a proof of infeasibility; no bridge fallback. Required decision: TSR target/AAC and landbase/curve review. Periods 16-19 remain short; model MAI 6.953 vs target profile average 7.264 m3/ha/yr on 54,444 ha THLB. Continuation from the solved schedule did not meet targets.

### tsa-43

- Published profile: 95,689,660 m3 over the 200-year horizon (source in `ws4/targets/base_case_source.json`; THLB 189,174 ha).
- Full budget result: objective 0.52263, 16/20 active targets met, min period ratio 0.766713, max period ratio 1.028272, 1,000,000 iterations in 632 s; exact replay True.
- Continuation: objective 0.52263, 16/20 targets met, min ratio 0.766713, 300,000 iterations in 130 s; still `targets_short`.
- Disposition: Resident state-watch scenario solve from the explicit seed did not meet all active published targets within its budget (objective 0.522633, 16/20 met, min period ratio 0.766713). This is targets_short, not a proof of infeasibility; no bridge fallback. Required decision: TSR target/AAC and landbase/curve review. Periods 10, 11, 14 and 15 remain short; model MAI 2.479 vs target profile average 2.529 m3/ha/yr on 189,174 ha THLB. Continuation from the solved schedule did not meet targets.

## Not a release decision

No release was rebuilt from this state. `bc-scale-v1.6` remains pinned to the previous dataset; publishing a new release requires maintainer approval. No feature is labelled “infeasible”; the remaining shortfalls are solver-budget outcomes requiring the recorded target/AAC/landbase or continuation decisions above.
