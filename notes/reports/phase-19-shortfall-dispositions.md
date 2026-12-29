# Phase 19 `targets_short` dispositions

Date: 2026-12-28

## Current status

No `targets_short` instances remain. All 35 contract-governed instances meet
their active published targets exactly (objective 0.0, exact replay) after the
P19.5 six-lane TSR regeneration rebuild, the P19.6 curve-derived treatment-age
refresh, and the P19.7 rebuild of the remaining eight generic fallback lanes.

The former shortfall lanes were resolved as follows. Historical solver runs were
always reported as `targets_short` outcomes, never as proof of infeasibility;
the legacy TIPSY bridge was never restored.

| TSA | Former shortfall | Root cause fixed in P19.7 | Current solver result |
|---|---|---|---|
| tsa-10 | 64,579,776 / 80,237,060 m3 | Generic 24-AU 1200/delay1/raw-SI input replaced by updated March 2010 DP Table 23 densities 4500/2000/1400/800, planted/natural split, delay 1/2, +10 m CWH hemlock OGSI, low-site/cottonwood existing curves; 4500 capped to TIPSY max 4444 | `targets_met` 80,317,401 / 80,237,060 m3 (39/39, objective 0.0, exact replay) |
| tsa-14 | 148,210,378 / 157,750,000 m3 | Table 22 weighted mixed composition methods (85/15/5 etc), densities 1066-1555, delay 2 planted/7 natural, GW spruce 20%/pine 9%, provincial SIBEC SI instead of generic single-species 1200/delay1/GW0/raw SI | `targets_met` 157,855,615 / 157,750,000 m3 (20/20, objective 0.0, exact replay) |
| tsa-15 | 23,470,473 / 31,135,900 m3 | Provincial biophysical PSL SI by AU/species band replaced raw VRI SI (including SX band fallback for spruce), Table 42 GW retained, Table 38 minimum harvest ages 60 pine / 80 non-pine applied instead of CMAI-derived ages | `targets_met` 31,135,902 / 31,135,900 m3 (20/20, objective 0.0, exact replay) |
| tsa-20 | 364,183,882 / 373,225,000 m3 | July 2013 DP Table 16 weighted mixed regimes (1400 stems/ha, delay 2, OAF1 20% pine-bearing, OAF2 5%), GW pine 7.176%/spruce 17.23%, provincial SI; replaced obsolete 2006 reference/generic input | `targets_met` 373,346,765 / 373,225,000 m3 (20/20, objective 0.0, exact replay) |
| tsa-27 | 37,458,106 / 42,388,000 m3 | Table 32 2000 stems/ha mixed future regimes, delay 2, OAF 15/5, paired average SI, Table 38 future GW Fdi 8.9/Lw 28/Sx 13.2%, Table 40 managed minimum harvest ages | `targets_met` 42,388,005 / 42,388,000 m3 (20/20, objective 0.0, exact replay) |
| tsa-31 | 113,434,681 / 113,520,000 m3 | Table 17 total-density mixed regimes and SIA-adjusted SI, corrected UNK_SX (AU 3103007) from balsam to Cw/Sx Good/Medium, flow-feasible non-declining seed ramp before the strict NDY solve | `targets_met` 113,615,002 / 113,520,000 m3 (39/39, objective 0.0, exact replay) |
| tsa-38 | 75,706,905 / 79,100,000 m3 | Table 27 zone/species/rating planted mixtures and effective future Table 28 GW, provincial PSL SI, corrected planted regeneration method (Plant rows had been normalized to natural) | `targets_met` 79,100,009 / 79,100,000 m3 (20/20, objective 0.0, exact replay) |
| tsa-43 | 93,798,049 / 95,689,660 m3 | Table A-9 managed rows 201/203/205/207 (mixed Hw/Pl/Sx/Bl, density 1100/1000, delay 3, OAF 15/5, 2% pine GW, inventory SI) replacing generic 1200/delay1/GW0/raw SI | `targets_met` 95,822,800 / 95,689,660 m3 (20/20, objective 0.0, exact replay) |

## Release closure

The maintainer approved the Phase 19 close-out and the v1.7 release on
2026-12-29. `bc-scale-v1.7` pins dataset `4300f2aa` and is now the release read
by the dashboard and verifier. No feature is labelled "infeasible".
