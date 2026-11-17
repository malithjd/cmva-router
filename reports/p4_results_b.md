# p4_results_b

_generated 2026-11-17 15:22_

| key | value |
|---|---|
| items | artifacts/eval/p4_test_b_items.csv |
| margin | 0.02 |

## Results (test)

| setting | config | n | rougeL | rougeL_multi | rtc | Δ rtc vs B1 | value_match | value_match_consensus | Δ value match vs B1 | Δ value match vs B2 | refusal |
|---|---|---|---|---|---|---|---|---|---|---|---|
| A | A1_aggregator | 1500 | 0.094 | 0.133 | 0.880 | +0.002 [-0.001, +0.006] | 0.441 | 0.348 | +0.168 [+0.155, +0.182] | +0.148 [+0.133, +0.164] | 0.002 |
| A | A2_profile_only | 1500 | 0.099 | 0.139 | 0.879 | +0.002 [-0.002, +0.005] | 0.411 | 0.342 | +0.138 [+0.126, +0.151] | +0.118 [+0.106, +0.132] | 0.004 |
| A | A3_router_profile_g17 | 1500 | 0.101 | 0.142 | 0.880 | +0.002 [-0.002, +0.005] | 0.419 | 0.347 | +0.146 [+0.135, +0.159] | +0.126 [+0.114, +0.139] | 0.003 |
| B | B1_single_all_values | 1500 | 0.096 | 0.135 | 0.878 | +0.000 [+0.000, +0.000] | 0.272 | 0.280 | +0.000 [+0.000, +0.000] | -0.020 [-0.031, -0.010] | 0.001 |
| B | B2_always_care | 1500 | 0.102 | 0.143 | 0.885 | +0.007 [+0.004, +0.011] | 0.292 | 0.303 | +0.020 [+0.010, +0.031] | +0.000 [+0.000, +0.000] | 0.007 |
| B | B3_router_top1 | 1500 | 0.101 | 0.142 | 0.883 | +0.006 [+0.002, +0.009] | 0.304 | 0.312 | +0.031 [+0.019, +0.042] | +0.011 [+0.002, +0.020] | 0.005 |
| B | B4_router_g17 | 1500 | 0.103 | 0.145 | 0.877 | -0.001 [-0.004, +0.003] | 0.293 | 0.302 | +0.020 [+0.010, +0.030] | +0.000 [-0.010, +0.010] | 0.005 |
| B | B5_router_g17_rag | 1500 | 0.114 | 0.159 | 0.874 | -0.004 [-0.009, +0.000] | 0.294 | 0.306 | +0.022 [+0.012, +0.032] | +0.002 [-0.009, +0.013] | 0.003 |

## Against A1 (D-034: matches = CI includes 0 and lies within ±0.02)

| config | rtc_profile − A1 | matches A1 on rtc_profile | vmatch_profile − A1 | matches A1 on vmatch_profile |
|---|---|---|---|---|
| A2_profile_only | -0.001 [-0.004, +0.003] | True | -0.030 [-0.040, -0.020] | False |
| A3_router_profile_g17 | -0.001 [-0.004, +0.003] | True | -0.022 [-0.032, -0.012] | False |
| B1_single_all_values | -0.002 [-0.006, +0.001] | True | -0.168 [-0.182, -0.155] | False |
| B2_always_care | +0.005 [+0.001, +0.009] | False | -0.148 [-0.164, -0.133] | False |
| B3_router_top1 | +0.003 [-0.001, +0.007] | True | -0.137 [-0.153, -0.122] | False |
| B4_router_g17 | -0.003 [-0.007, +0.001] | True | -0.148 [-0.163, -0.134] | False |
| B5_router_g17_rag | -0.007 [-0.011, -0.002] | False | -0.146 [-0.161, -0.132] | False |

## G17 and G11: paired value-match differences by question type

| comparison | questions | n | value match diff [95% CI] | excludes_0 |
|---|---|---|---|---|
| B4_router_g17 − B3_router_top1 | single-value | 772 | -0.006 [-0.020, +0.008] | False |
| B4_router_g17 − B3_router_top1 | multi-value | 728 | -0.016 [-0.030, -0.003] | True |
| B4_router_g17 − B1_single_all_values | single-value | 772 | +0.023 [+0.010, +0.037] | True |
| B4_router_g17 − B1_single_all_values | multi-value | 728 | +0.017 [+0.005, +0.030] | True |
| B4_router_g17 − B2_always_care | single-value | 772 | +0.004 [-0.011, +0.018] | False |
| B4_router_g17 − B2_always_care | multi-value | 728 | -0.004 [-0.019, +0.010] | False |
| A3_router_profile_g17 − A2_profile_only | single-value | 772 | +0.009 [+0.001, +0.017] | True |
| A3_router_profile_g17 − A2_profile_only | multi-value | 728 | +0.008 [-0.001, +0.016] | False |
| B5_router_g17_rag − B4_router_g17 | single-value | 772 | +0.001 [-0.013, +0.015] | False |
| B5_router_g17_rag − B4_router_g17 | multi-value | 728 | +0.002 [-0.010, +0.015] | False |

## Value match by question type

| config | multi | single |
|---|---|---|
| A1_aggregator | 0.391 | 0.487 |
| A2_profile_only | 0.350 | 0.468 |
| A3_router_profile_g17 | 0.357 | 0.477 |
| B1_single_all_values | 0.210 | 0.332 |
| B2_always_care | 0.231 | 0.350 |
| B3_router_top1 | 0.243 | 0.361 |
| B4_router_g17 | 0.227 | 0.355 |
| B5_router_g17_rag | 0.229 | 0.356 |

## Efficiency

| config | calls | latency_p50 | latency_p95 | latency_items | completion_tokens_per_item | words_mean |
|---|---|---|---|---|---|---|
| A1_aggregator | 6.000 | 0.675 | 0.848 | 100 | 197.941 | 23.717 |
| A2_profile_only | 1.000 | 0.294 | 0.396 | 100 | 33.734 | 24.153 |
| A3_router_profile_g17 | 1.000 | 0.294 | 0.395 | 100 | 33.643 | 24.170 |
| B1_single_all_values | 1.000 | 0.294 | 0.404 | 100 | 34.012 | 24.242 |
| B2_always_care | 1.000 | 0.299 | 0.395 | 100 | 34.253 | 24.849 |
| B3_router_top1 | 1.000 | 0.294 | 0.396 | 100 | 33.806 | 24.440 |
| B4_router_g17 | 1.000 | 0.287 | 0.378 | 100 | 33.300 | 23.878 |
| B5_router_g17_rag | 1.000 | 0.280 | 0.380 | 100 | 30.462 | 21.783 |
