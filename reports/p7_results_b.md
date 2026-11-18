# p7_results_b

_generated 2026-11-18 15:50_

| key | value |
|---|---|
| items | artifacts/eval/test_sft2_b_items.csv |
| margin | 0.02 |

## Results (test)

| setting | config | n | rougeL | rougeL_multi | rtc | Δ rtc vs B1 | value_match | value_match_consensus | Δ value match vs B1 | Δ value match vs B2 | refusal |
|---|---|---|---|---|---|---|---|---|---|---|---|
| B | B0_no_values | 1500 | 0.223 | 0.336 | 0.751 | +0.015 [+0.009, +0.022] | 0.261 | 0.262 | +0.015 [+0.005, +0.025] | -0.007 [-0.013, +0.001] | 0.001 |
| A | A2_profile_only | 1500 | 0.225 | 0.336 | 0.754 | +0.019 [+0.012, +0.026] | 0.313 | 0.286 | +0.067 [+0.055, +0.078] | +0.045 [+0.036, +0.057] | 0.001 |
| A | A3_router_profile_g17 | 1500 | 0.223 | 0.333 | 0.753 | +0.018 [+0.010, +0.025] | 0.313 | 0.287 | +0.067 [+0.056, +0.080] | +0.046 [+0.036, +0.057] | 0.001 |
| B | B1_single_all_values | 1500 | 0.219 | 0.331 | 0.735 | +0.000 [+0.000, +0.000] | 0.246 | 0.249 | +0.000 [+0.000, +0.000] | -0.021 [-0.033, -0.011] | 0.001 |
| B | B2_always_care | 1500 | 0.223 | 0.335 | 0.765 | +0.030 [+0.023, +0.037] | 0.268 | 0.270 | +0.021 [+0.011, +0.033] | +0.000 [+0.000, +0.000] | 0.001 |
| B | B3_router_top1 | 1500 | 0.222 | 0.334 | 0.760 | +0.025 [+0.018, +0.032] | 0.269 | 0.269 | +0.023 [+0.012, +0.035] | +0.002 [-0.004, +0.008] | 0.001 |
| B | B4_router_g17 | 1500 | 0.225 | 0.335 | 0.749 | +0.014 [+0.007, +0.021] | 0.264 | 0.266 | +0.018 [+0.007, +0.028] | -0.004 [-0.014, +0.007] | 0.001 |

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
| B4_router_g17 − B3_router_top1 | single-value | 772 | +0.002 [-0.013, +0.017] | False |
| B4_router_g17 − B3_router_top1 | multi-value | 728 | -0.014 [-0.028, +0.001] | False |
| B4_router_g17 − B1_single_all_values | single-value | 772 | +0.026 [+0.011, +0.041] | True |
| B4_router_g17 − B1_single_all_values | multi-value | 728 | +0.009 [-0.005, +0.022] | False |
| B4_router_g17 − B2_always_care | single-value | 772 | +0.006 [-0.008, +0.021] | False |
| B4_router_g17 − B2_always_care | multi-value | 728 | -0.014 [-0.028, -0.000] | True |
| A3_router_profile_g17 − A2_profile_only | single-value | 772 | +0.001 [-0.004, +0.007] | False |
| A3_router_profile_g17 − A2_profile_only | multi-value | 728 | -0.000 [-0.006, +0.006] | False |

## Value match by question type

| config | multi | single |
|---|---|---|
| B0_no_values | 0.204 | 0.315 |
| A2_profile_only | 0.248 | 0.374 |
| A3_router_profile_g17 | 0.247 | 0.376 |
| B1_single_all_values | 0.187 | 0.302 |
| B2_always_care | 0.210 | 0.322 |
| B3_router_top1 | 0.210 | 0.326 |
| B4_router_g17 | 0.196 | 0.328 |

## Efficiency

| config | calls | latency_p50 | latency_p95 | latency_items | completion_tokens_per_item | words_mean |
|---|---|---|---|---|---|---|
| B0_no_values | 1.000 | 0.181 | 0.312 | 100 | 12.647 | 10.030 |
| A2_profile_only | 1.000 | 0.180 | 0.324 | 100 | 12.261 | 9.674 |
| A3_router_profile_g17 | 1.000 | 0.180 | 0.312 | 100 | 12.341 | 9.750 |
| B1_single_all_values | 1.000 | 0.180 | 0.288 | 100 | 11.972 | 9.424 |
| B2_always_care | 1.000 | 0.180 | 0.301 | 100 | 12.660 | 10.149 |
| B3_router_top1 | 1.000 | 0.180 | 0.314 | 100 | 12.527 | 9.977 |
| B4_router_g17 | 1.000 | 0.167 | 0.311 | 100 | 12.467 | 9.893 |
