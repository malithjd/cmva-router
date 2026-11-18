# dev_sft3

_generated 2026-11-18 15:16_

| key | value |
|---|---|
| generations | artifacts/runs/dev_sft3.jsonl |
| eval_set | /Users/malithj/Desktop/Masters/Fall 2026/NLP/CMVA/cmva-router/data/eval/eval_set_dev_v1.csv |
| eval_set_sha256 | 8ef37c51360fb13658d90486317aa1f5e03eee94fbd55690dce39016514ff9c8 |
| reward_model | True |
| value_expression_model | True |

## Per-config summary

| config | setting | coverage | rouge1 | rouge2 | rougeL | rougeLsum | rouge1_multi | rouge2_multi | rougeL_multi | rougeLsum_multi | rtc_profile | rtc_consensus | vmatch_profile | vmatch_consensus | refusal_rate | ai_deflection_rate | words_mean | calls_mean | latency_p50 | latency_p95 | completion_tokens |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B0_no_values | B | 300/300 | 0.274 | 0.107 | 0.251 | 0.251 | 0.376 | 0.176 | 0.349 | 0.349 | 0.754 | 0.754 | 0.228 | 0.260 | 0.003 | 0.000 | 10.163 | 1.000 |  |  | 3806 |
| A2_profile_only | A | 300/300 | 0.269 | 0.104 | 0.248 | 0.248 | 0.376 | 0.179 | 0.347 | 0.347 | 0.764 | 0.765 | 0.292 | 0.279 | 0.000 | 0.000 | 10.063 | 1.000 |  |  | 3822 |
| A3_router_profile_g17 | A | 300/300 | 0.269 | 0.104 | 0.248 | 0.248 | 0.375 | 0.176 | 0.345 | 0.345 | 0.764 | 0.765 | 0.294 | 0.278 | 0.000 | 0.000 | 10.107 | 1.000 |  |  | 3832 |
| B1_single_all_values | B | 300/300 | 0.267 | 0.105 | 0.248 | 0.248 | 0.367 | 0.175 | 0.343 | 0.343 | 0.750 | 0.751 | 0.220 | 0.247 | 0.003 | 0.003 | 9.790 | 1.000 |  |  | 3707 |
| B2_always_care | B | 300/300 | 0.279 | 0.107 | 0.255 | 0.255 | 0.378 | 0.175 | 0.348 | 0.348 | 0.770 | 0.770 | 0.248 | 0.270 | 0.000 | 0.000 | 10.507 | 1.000 |  |  | 3917 |
| B3_router_top1 | B | 300/300 | 0.272 | 0.103 | 0.248 | 0.248 | 0.379 | 0.177 | 0.347 | 0.347 | 0.768 | 0.768 | 0.257 | 0.272 | 0.000 | 0.000 | 10.270 | 1.000 |  |  | 3868 |
| B4_router_g17 | B | 300/300 | 0.270 | 0.105 | 0.249 | 0.249 | 0.377 | 0.181 | 0.349 | 0.349 | 0.758 | 0.759 | 0.253 | 0.272 | 0.000 | 0.003 | 10.167 | 1.000 |  |  | 3833 |

## rᵀc by question type (single vs multi-value)

| config | rtc_profile_single | rtc_profile_multi |
|---|---|---|
| B0_no_values | 0.772 | 0.733 |
| A2_profile_only | 0.777 | 0.749 |
| A3_router_profile_g17 | 0.779 | 0.748 |
| B1_single_all_values | 0.770 | 0.728 |
| B2_always_care | 0.784 | 0.753 |
| B3_router_top1 | 0.784 | 0.749 |
| B4_router_g17 | 0.776 | 0.739 |

## Value match by question type (single vs multi-value)

| config | vmatch_profile_single | vmatch_profile_multi |
|---|---|---|
| B0_no_values | 0.273 | 0.179 |
| A2_profile_only | 0.354 | 0.222 |
| A3_router_profile_g17 | 0.356 | 0.225 |
| B1_single_all_values | 0.263 | 0.172 |
| B2_always_care | 0.301 | 0.190 |
| B3_router_top1 | 0.313 | 0.195 |
| B4_router_g17 | 0.304 | 0.196 |

## Paired bootstrap vs B1_single_all_values (95% CI)

| config | vs | metric | n | estimate | ci_low | ci_high | share_resamples_le_0 | excludes_0 |
|---|---|---|---|---|---|---|---|---|
| B0_no_values | B1_single_all_values | rtc_profile | 300 | 0.004 | -0.010 | 0.019 | 0.308 | False |
| B0_no_values | B1_single_all_values | vmatch_profile | 300 | 0.009 | -0.012 | 0.028 | 0.212 | False |
| B0_no_values | B1_single_all_values | rougeL_multi | 300 | 0.006 | -0.005 | 0.018 | 0.125 | False |
| A2_profile_only | B1_single_all_values | rtc_profile | 300 | 0.014 | -0.001 | 0.029 | 0.040 | False |
| A2_profile_only | B1_single_all_values | vmatch_profile | 300 | 0.072 | 0.046 | 0.098 | 0.000 | True |
| A2_profile_only | B1_single_all_values | rougeL_multi | 300 | 0.005 | -0.007 | 0.017 | 0.216 | False |
| A3_router_profile_g17 | B1_single_all_values | rtc_profile | 300 | 0.014 | -0.001 | 0.030 | 0.037 | False |
| A3_router_profile_g17 | B1_single_all_values | vmatch_profile | 300 | 0.074 | 0.047 | 0.100 | 0.000 | True |
| A3_router_profile_g17 | B1_single_all_values | rougeL_multi | 300 | 0.003 | -0.009 | 0.015 | 0.332 | False |
| B2_always_care | B1_single_all_values | rtc_profile | 300 | 0.020 | 0.004 | 0.035 | 0.004 | True |
| B2_always_care | B1_single_all_values | vmatch_profile | 300 | 0.028 | 0.007 | 0.050 | 0.007 | True |
| B2_always_care | B1_single_all_values | rougeL_multi | 300 | 0.005 | -0.007 | 0.018 | 0.200 | False |
| B3_router_top1 | B1_single_all_values | rtc_profile | 300 | 0.018 | 0.002 | 0.032 | 0.013 | True |
| B3_router_top1 | B1_single_all_values | vmatch_profile | 300 | 0.037 | 0.013 | 0.060 | 0.003 | True |
| B3_router_top1 | B1_single_all_values | rougeL_multi | 300 | 0.004 | -0.007 | 0.016 | 0.226 | False |
| B4_router_g17 | B1_single_all_values | rtc_profile | 300 | 0.008 | -0.006 | 0.022 | 0.136 | False |
| B4_router_g17 | B1_single_all_values | vmatch_profile | 300 | 0.033 | 0.011 | 0.056 | 0.003 | True |
| B4_router_g17 | B1_single_all_values | rougeL_multi | 300 | 0.007 | -0.004 | 0.018 | 0.098 | False |
