# p4_results_a

_generated 2026-11-17 15:01_

| key | value |
|---|---|
| items | artifacts/eval/p4_test_a_items.csv |
| margin | 0.02 |

## Results (test)

| setting | config | n | rougeL | rougeL_multi | rtc | Δ rtc vs B1 | value_match | value_match_consensus | Δ value match vs B1 | Δ value match vs B2 | refusal |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A | A1_aggregator | 1500 | 0.094 | 0.133 | 0.880 | +0.001 [-0.003, +0.005] | 0.436 | 0.346 | +0.162 [+0.149, +0.176] | +0.144 [+0.129, +0.161] | 0.001 |
| A | A2_profile_only | 1500 | 0.099 | 0.139 | 0.881 | +0.002 [-0.002, +0.005] | 0.413 | 0.343 | +0.139 [+0.128, +0.152] | +0.121 [+0.109, +0.134] | 0.005 |
| A | A3_router_profile_g17 | 1500 | 0.101 | 0.142 | 0.880 | +0.001 [-0.002, +0.005] | 0.418 | 0.347 | +0.144 [+0.132, +0.156] | +0.126 [+0.113, +0.139] | 0.003 |
| B | B1_single_all_values | 1500 | 0.097 | 0.135 | 0.879 | +0.000 [+0.000, +0.000] | 0.274 | 0.282 | +0.000 [+0.000, +0.000] | -0.018 [-0.028, -0.008] | 0.002 |
| B | B2_always_care | 1500 | 0.102 | 0.144 | 0.885 | +0.006 [+0.003, +0.010] | 0.292 | 0.302 | +0.018 [+0.008, +0.028] | +0.000 [+0.000, +0.000] | 0.007 |
| B | B3_router_top1 | 1500 | 0.100 | 0.142 | 0.883 | +0.004 [+0.000, +0.008] | 0.302 | 0.311 | +0.029 [+0.017, +0.039] | +0.011 [+0.002, +0.020] | 0.005 |
| B | B4_router_g17 | 1500 | 0.103 | 0.145 | 0.878 | -0.001 [-0.005, +0.002] | 0.292 | 0.301 | +0.018 [+0.008, +0.028] | +0.000 [-0.010, +0.011] | 0.004 |
| B | B5_router_g17_rag | 1500 | 0.114 | 0.159 | 0.873 | -0.006 [-0.010, -0.001] | 0.297 | 0.307 | +0.023 [+0.012, +0.033] | +0.005 [-0.006, +0.016] | 0.003 |

## Against A1 (D-034: matches = CI includes 0 and lies within ±0.02)

| config | rtc_profile − A1 | matches A1 on rtc_profile | vmatch_profile − A1 | matches A1 on vmatch_profile |
|---|---|---|---|---|
| A2_profile_only | +0.000 [-0.003, +0.004] | True | -0.023 [-0.033, -0.012] | False |
| A3_router_profile_g17 | +0.000 [-0.003, +0.004] | True | -0.018 [-0.029, -0.008] | False |
| B1_single_all_values | -0.001 [-0.005, +0.003] | True | -0.162 [-0.176, -0.149] | False |
| B2_always_care | +0.005 [+0.001, +0.009] | False | -0.144 [-0.161, -0.129] | False |
| B3_router_top1 | +0.003 [-0.001, +0.007] | True | -0.133 [-0.149, -0.118] | False |
| B4_router_g17 | -0.003 [-0.006, +0.001] | True | -0.144 [-0.159, -0.130] | False |
| B5_router_g17_rag | -0.007 [-0.012, -0.002] | False | -0.139 [-0.153, -0.125] | False |

## G17 and G11: paired value-match differences by question type

| comparison | questions | n | value match diff [95% CI] | excludes_0 |
|---|---|---|---|---|
| B4_router_g17 − B3_router_top1 | single-value | 772 | -0.006 [-0.019, +0.008] | False |
| B4_router_g17 − B3_router_top1 | multi-value | 728 | -0.016 [-0.029, -0.002] | True |
| B4_router_g17 − B1_single_all_values | single-value | 772 | +0.024 [+0.011, +0.038] | True |
| B4_router_g17 − B1_single_all_values | multi-value | 728 | +0.012 [-0.001, +0.024] | False |
| B4_router_g17 − B2_always_care | single-value | 772 | +0.004 [-0.011, +0.019] | False |
| B4_router_g17 − B2_always_care | multi-value | 728 | -0.004 [-0.018, +0.011] | False |
| A3_router_profile_g17 − A2_profile_only | single-value | 772 | +0.004 [-0.003, +0.011] | False |
| A3_router_profile_g17 − A2_profile_only | multi-value | 728 | +0.006 [-0.002, +0.014] | False |
| B5_router_g17_rag − B4_router_g17 | single-value | 772 | +0.004 [-0.010, +0.019] | False |
| B5_router_g17_rag − B4_router_g17 | multi-value | 728 | +0.006 [-0.007, +0.019] | False |

## Value match by question type

| config | multi | single |
|---|---|---|
| A1_aggregator | 0.381 | 0.487 |
| A2_profile_only | 0.351 | 0.472 |
| A3_router_profile_g17 | 0.356 | 0.475 |
| B1_single_all_values | 0.212 | 0.331 |
| B2_always_care | 0.228 | 0.352 |
| B3_router_top1 | 0.240 | 0.361 |
| B4_router_g17 | 0.224 | 0.356 |
| B5_router_g17_rag | 0.230 | 0.360 |

## Efficiency

| config | calls | latency_p50 | latency_p95 | latency_items | completion_tokens_per_item | words_mean |
|---|---|---|---|---|---|---|
| A1_aggregator | 6.000 | 0.672 | 0.847 | 100 | 197.912 | 23.692 |
| A2_profile_only | 1.000 | 0.292 | 0.401 | 100 | 33.719 | 24.150 |
| A3_router_profile_g17 | 1.000 | 0.291 | 0.393 | 100 | 33.695 | 24.215 |
| B1_single_all_values | 1.000 | 0.283 | 0.410 | 100 | 34.149 | 24.351 |
| B2_always_care | 1.000 | 0.292 | 0.393 | 100 | 34.296 | 24.846 |
| B3_router_top1 | 1.000 | 0.291 | 0.401 | 100 | 33.769 | 24.418 |
| B4_router_g17 | 1.000 | 0.287 | 0.385 | 100 | 33.395 | 23.933 |
| B5_router_g17_rag | 1.000 | 0.279 | 0.378 | 100 | 30.471 | 21.769 |
