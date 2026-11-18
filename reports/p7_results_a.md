# p7_results_a

_generated 2026-11-18 15:50_

| key | value |
|---|---|
| items | artifacts/eval/test_sft2_a_items.csv |
| margin | 0.02 |

## Results (test)

| setting | config | n | rougeL | rougeL_multi | rtc | Δ rtc vs B1 | value_match | value_match_consensus | Δ value match vs B1 | Δ value match vs B2 | refusal |
|---|---|---|---|---|---|---|---|---|---|---|---|
| B | B0_no_values | 1500 | 0.224 | 0.337 | 0.752 | +0.017 [+0.011, +0.024] | 0.259 | 0.261 | +0.014 [+0.003, +0.024] | -0.007 [-0.014, +0.001] | 0.001 |
| A | A2_profile_only | 1500 | 0.224 | 0.335 | 0.754 | +0.019 [+0.012, +0.027] | 0.314 | 0.286 | +0.068 [+0.057, +0.080] | +0.048 [+0.038, +0.059] | 0.001 |
| A | A3_router_profile_g17 | 1500 | 0.223 | 0.333 | 0.754 | +0.020 [+0.012, +0.027] | 0.315 | 0.289 | +0.069 [+0.058, +0.082] | +0.049 [+0.039, +0.060] | 0.001 |
| B | B1_single_all_values | 1500 | 0.219 | 0.331 | 0.735 | +0.000 [+0.000, +0.000] | 0.246 | 0.249 | +0.000 [+0.000, +0.000] | -0.020 [-0.031, -0.010] | 0.001 |
| B | B2_always_care | 1500 | 0.223 | 0.335 | 0.765 | +0.030 [+0.024, +0.037] | 0.266 | 0.268 | +0.020 [+0.010, +0.031] | +0.000 [+0.000, +0.000] | 0.001 |
| B | B3_router_top1 | 1500 | 0.223 | 0.334 | 0.759 | +0.024 [+0.018, +0.031] | 0.270 | 0.269 | +0.024 [+0.013, +0.036] | +0.004 [-0.003, +0.010] | 0.001 |
| B | B4_router_g17 | 1500 | 0.225 | 0.336 | 0.749 | +0.015 [+0.008, +0.021] | 0.263 | 0.266 | +0.017 [+0.007, +0.028] | -0.003 [-0.014, +0.008] | 0.001 |

## Against A1 (D-034: matches = CI includes 0 and lies within ±0.02)

| config |
|---|
| B0_no_values |
| A2_profile_only |
| A3_router_profile_g17 |
| B1_single_all_values |
| B2_always_care |
| B3_router_top1 |
| B4_router_g17 |

## G17 and G11: paired value-match differences by question type

| comparison | questions | n | value match diff [95% CI] | excludes_0 |
|---|---|---|---|---|
| B4_router_g17 − B3_router_top1 | single-value | 772 | -0.000 [-0.014, +0.015] | False |
| B4_router_g17 − B3_router_top1 | multi-value | 728 | -0.013 [-0.027, +0.002] | False |
| B4_router_g17 − B1_single_all_values | single-value | 772 | +0.025 [+0.010, +0.039] | True |
| B4_router_g17 − B1_single_all_values | multi-value | 728 | +0.010 [-0.004, +0.023] | False |
| B4_router_g17 − B2_always_care | single-value | 772 | +0.007 [-0.008, +0.022] | False |
| B4_router_g17 − B2_always_care | multi-value | 728 | -0.013 [-0.028, +0.001] | False |
| A3_router_profile_g17 − A2_profile_only | single-value | 772 | +0.002 [-0.003, +0.007] | False |
| A3_router_profile_g17 − A2_profile_only | multi-value | 728 | +0.000 [-0.007, +0.007] | False |

## Value match by question type

| config | multi | single |
|---|---|---|
| B0_no_values | 0.203 | 0.312 |
| A2_profile_only | 0.249 | 0.375 |
| A3_router_profile_g17 | 0.249 | 0.377 |
| B1_single_all_values | 0.188 | 0.301 |
| B2_always_care | 0.210 | 0.319 |
| B3_router_top1 | 0.210 | 0.326 |
| B4_router_g17 | 0.197 | 0.325 |

## Efficiency

| config | calls | latency_p50 | latency_p95 | latency_items | completion_tokens_per_item | words_mean |
|---|---|---|---|---|---|---|
| B0_no_values | 1.000 | 0.180 | 0.312 | 100 | 12.631 | 10.021 |
| A2_profile_only | 1.000 | 0.180 | 0.324 | 100 | 12.287 | 9.697 |
| A3_router_profile_g17 | 1.000 | 0.180 | 0.312 | 100 | 12.318 | 9.733 |
| B1_single_all_values | 1.000 | 0.180 | 0.288 | 100 | 11.935 | 9.396 |
| B2_always_care | 1.000 | 0.181 | 0.302 | 100 | 12.615 | 10.109 |
| B3_router_top1 | 1.000 | 0.180 | 0.314 | 100 | 12.489 | 9.941 |
| B4_router_g17 | 1.000 | 0.167 | 0.311 | 100 | 12.462 | 9.892 |
