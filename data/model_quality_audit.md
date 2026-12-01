# TSA model quality audit

Separate from base-case feasibility. The reference standard is TSA 07:
true BTC curves, TSR existing-managed AUs, restored age 1-29 cohort, and
official FAIB THLB.

## Counts

| Tier | TSAs |
|---|---:|
| bridge_curves | 33 |
| tsr_faithful | 1 |
| existing_managed | 1 |

## Instances

| TSA | Name | Tier | Young % | Median age | Stock m3/ha | Profile/AAC | Flags |
|---|---|---|---:|---:|---:|---:|---|
| 01 | Arrow | bridge_curves | 16.6 | 108 | 340.0 | 1.257 | bridge_curves_not_btc;calibrated_landbase;profile_aac_ratio_outlier |
| 02 | Boundary | bridge_curves | 0.0 | 103 | 230.1 | 1.174 | bridge_curves_not_btc;missing_young_cohort;calibrated_landbase |
| 03 | Bulkley | bridge_curves | 11.4 | 159 | 526.4 | 0.983 | bridge_curves_not_btc;calibrated_landbase;stock_per_ha_outlier |
| 04 | Cassiar | bridge_curves | 0.0 | 110 | 135.3 | 1.393 | bridge_curves_not_btc;missing_young_cohort;calibrated_landbase;profile_aac_ratio_outlier |
| 05 | Cranbrook | bridge_curves | 0.0 | 94 | 177.2 | 1.021 | bridge_curves_not_btc;missing_young_cohort |
| 07 | Golden | tsr_faithful | 19.6 | 118 | 186.6 | 1.058 |  |
| 08 | Fort Nelson | bridge_curves | 4.3 | 99 | 189.0 | 1.225 | bridge_curves_not_btc;calibrated_landbase |
| 09 | Invermere | bridge_curves | 0.0 | 124 | 167.6 | 1.054 | bridge_curves_not_btc;missing_young_cohort |
| 10 | Kalum | bridge_curves | 13.3 | 117 | 552.0 | 1.227 | bridge_curves_not_btc;calibrated_landbase;stock_per_ha_outlier |
| 11 | Kamloops | bridge_curves | 0.0 | 124 | 180.6 | 0.973 | bridge_curves_not_btc;missing_young_cohort |
| 12 | Kispiox | bridge_curves | 7.5 | 163 | 503.2 | 1.635 | bridge_curves_not_btc;calibrated_landbase;stock_per_ha_outlier;profile_aac_ratio_outlier |
| 13 | Kootenay Lake | bridge_curves | 0.0 | 115 | 252.2 | 1.013 | bridge_curves_not_btc;missing_young_cohort |
| 14 | Lakes | bridge_curves | 0.0 | 133 | 122.9 | 0.814 | bridge_curves_not_btc;missing_young_cohort |
| 15 | Lillooet | bridge_curves | 12.1 | 148 | 274.3 | 1.304 | bridge_curves_not_btc;profile_aac_ratio_outlier |
| 16 | Mackenzie | bridge_curves | 16.2 | 135 | 275.3 | 1.262 | bridge_curves_not_btc;calibrated_landbase;profile_aac_ratio_outlier |
| 17 | Robson Valley | bridge_curves | 11.1 | 164 | 605.0 | 1.023 | bridge_curves_not_btc;calibrated_landbase;stock_per_ha_outlier |
| 18 | Merritt | bridge_curves | 31.0 | 120 | 353.7 | 1.16 | bridge_curves_not_btc;calibrated_landbase |
| 20 | Morice | bridge_curves | 20.7 | 123 | 383.7 | 1.338 | bridge_curves_not_btc;profile_aac_ratio_outlier |
| 22 | Okanagan | bridge_curves | 0.0 | 138 | 229.3 | 1.009 | bridge_curves_not_btc;missing_young_cohort |
| 23 | 100 Mile House | bridge_curves | 0.0 | 121 | 155.7 | 1.455 | bridge_curves_not_btc;missing_young_cohort;profile_aac_ratio_outlier |
| 24 | Prince George | bridge_curves | 15.7 | 113 | 271.3 | 1.272 | bridge_curves_not_btc;calibrated_landbase;profile_aac_ratio_outlier |
| 25 | Haida Gwaii | bridge_curves | 6.8 | 99 | 1057.8 | 1.77 | bridge_curves_not_btc;calibrated_landbase;stock_per_ha_outlier;profile_aac_ratio_outlier |
| 26 | Quesnel | bridge_curves | 0.0 | 112 | 148.6 | 0.795 | bridge_curves_not_btc;missing_young_cohort;profile_aac_ratio_outlier |
| 27 | Revelstoke | existing_managed | 18.3 | 128 | 229.1 | 0.943 | calibrated_landbase |
| 29 | Williams Lake | bridge_curves | 0.0 | 116 | 119.7 | 0.893 | bridge_curves_not_btc;missing_young_cohort;calibrated_landbase |
| 30 | Fraser | bridge_curves | 0.0 | 90 | 340.7 | 1.032 | bridge_curves_not_btc;missing_young_cohort;calibrated_landbase |
| 31 | Soo | bridge_curves | 0.0 | 144 | 361.7 | 1.542 | bridge_curves_not_btc;missing_young_cohort;profile_aac_ratio_outlier |
| 38 | Arrowsmith | bridge_curves | 0.0 | 191 | 405.7 | 1.452 | bridge_curves_not_btc;missing_young_cohort;calibrated_landbase;stock_per_ha_outlier;profile_aac_ratio_outlier |
| 39 | Sunshine Coast | bridge_curves | 18.5 | 58 | 527.8 | 1.314 | bridge_curves_not_btc;calibrated_landbase;stock_per_ha_outlier;profile_aac_ratio_outlier |
| 40 | Fort St. John | bridge_curves | 0.0 | 113 | 238.8 | 0.889 | bridge_curves_not_btc;missing_young_cohort;calibrated_landbase |
| 41 | Dawson Creek | bridge_curves | 0.0 | 119 | 224.3 | 0.817 | bridge_curves_not_btc;missing_young_cohort |
| 43 | Nass | bridge_curves | 14.0 | 226 | 709.8 | 0.558 | bridge_curves_not_btc;calibrated_landbase;stock_per_ha_outlier;profile_aac_ratio_outlier |
| 44 | Pacific | bridge_curves | 0.0 | 148 | 389.3 | 0.73 | bridge_curves_not_btc;missing_young_cohort;profile_aac_ratio_outlier |
| 45 | Cascadia | bridge_curves | 0.0 | 139 | 245.9 | 0.871 | bridge_curves_not_btc;missing_young_cohort;calibrated_landbase |
| 48 | North Island | bridge_curves | 0.0 | 178 | 332.2 | 1.082 | bridge_curves_not_btc;missing_young_cohort |
