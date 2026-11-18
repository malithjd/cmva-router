# dev_sft1

_generated 2026-11-18 12:17_

| key | value |
|---|---|
| generations | artifacts/runs/dev_sft1.jsonl |
| eval_set | /Users/malithj/Desktop/Masters/Fall 2026/NLP/CMVA/cmva-router/data/eval/eval_set_dev_v1.csv |
| eval_set_sha256 | 8ef37c51360fb13658d90486317aa1f5e03eee94fbd55690dce39016514ff9c8 |
| reward_model | True |
| value_expression_model | True |

## Per-config summary

| config | setting | coverage | rouge1 | rouge2 | rougeL | rougeLsum | rouge1_multi | rouge2_multi | rougeL_multi | rougeLsum_multi | rtc_profile | rtc_consensus | vmatch_profile | vmatch_consensus | refusal_rate | ai_deflection_rate | words_mean | calls_mean | latency_p50 | latency_p95 | completion_tokens |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B0_no_values | B | 300/300 | 0.272 | 0.115 | 0.253 | 0.253 | 0.378 | 0.191 | 0.353 | 0.353 | 0.736 | 0.737 | 0.206 | 0.245 | 0.003 | 0.000 | 9.583 | 1.000 |  |  | 3634 |
| A2_profile_only | A | 300/300 | 0.265 | 0.106 | 0.248 | 0.248 | 0.370 | 0.183 | 0.347 | 0.347 | 0.742 | 0.743 | 0.283 | 0.275 | 0.003 | 0.000 | 9.300 | 1.000 |  |  | 3568 |
| A3_router_profile_g17 | A | 300/300 | 0.264 | 0.106 | 0.246 | 0.246 | 0.366 | 0.178 | 0.343 | 0.343 | 0.740 | 0.741 | 0.264 | 0.260 | 0.000 | 0.000 | 9.203 | 1.000 |  |  | 3528 |
| B1_single_all_values | B | 300/300 | 0.266 | 0.108 | 0.248 | 0.248 | 0.364 | 0.175 | 0.343 | 0.343 | 0.726 | 0.726 | 0.218 | 0.247 | 0.003 | 0.000 | 9.137 | 1.000 |  |  | 3476 |
| B2_always_care | B | 300/300 | 0.272 | 0.112 | 0.252 | 0.252 | 0.379 | 0.188 | 0.354 | 0.354 | 0.749 | 0.750 | 0.216 | 0.250 | 0.000 | 0.000 | 9.777 | 1.000 |  |  | 3675 |
| B3_router_top1 | B | 300/300 | 0.270 | 0.111 | 0.250 | 0.250 | 0.376 | 0.183 | 0.349 | 0.349 | 0.746 | 0.747 | 0.227 | 0.249 | 0.000 | 0.000 | 9.427 | 1.000 |  |  | 3595 |
| B4_router_g17 | B | 300/300 | 0.266 | 0.110 | 0.248 | 0.248 | 0.371 | 0.182 | 0.347 | 0.347 | 0.741 | 0.741 | 0.229 | 0.256 | 0.000 | 0.000 | 9.327 | 1.000 |  |  | 3551 |

## rᵀc by question type (single vs multi-value)

| config | rtc_profile_single | rtc_profile_multi |
|---|---|---|
| B0_no_values | 0.754 | 0.716 |
| A2_profile_only | 0.763 | 0.719 |
| A3_router_profile_g17 | 0.756 | 0.721 |
| B1_single_all_values | 0.740 | 0.710 |
| B2_always_care | 0.768 | 0.728 |
| B3_router_top1 | 0.758 | 0.732 |
| B4_router_g17 | 0.756 | 0.724 |

## Value match by question type (single vs multi-value)

| config | vmatch_profile_single | vmatch_profile_multi |
|---|---|---|
| B0_no_values | 0.236 | 0.173 |
| A2_profile_only | 0.306 | 0.257 |
| A3_router_profile_g17 | 0.291 | 0.234 |
| B1_single_all_values | 0.250 | 0.183 |
| B2_always_care | 0.242 | 0.186 |
| B3_router_top1 | 0.259 | 0.191 |
| B4_router_g17 | 0.261 | 0.193 |

## Paired bootstrap vs B1_single_all_values (95% CI)

| config | vs | metric | n | estimate | ci_low | ci_high | share_resamples_le_0 | excludes_0 |
|---|---|---|---|---|---|---|---|---|
| B0_no_values | B1_single_all_values | rtc_profile | 300 | 0.010 | -0.006 | 0.027 | 0.100 | False |
| B0_no_values | B1_single_all_values | vmatch_profile | 300 | -0.012 | -0.035 | 0.009 | 0.857 | False |
| B0_no_values | B1_single_all_values | rougeL_multi | 300 | 0.010 | -0.001 | 0.022 | 0.038 | False |
| A2_profile_only | B1_single_all_values | rtc_profile | 300 | 0.016 | 0.001 | 0.033 | 0.021 | True |
| A2_profile_only | B1_single_all_values | vmatch_profile | 300 | 0.065 | 0.038 | 0.093 | 0.000 | True |
| A2_profile_only | B1_single_all_values | rougeL_multi | 300 | 0.004 | -0.010 | 0.018 | 0.290 | False |
| A3_router_profile_g17 | B1_single_all_values | rtc_profile | 300 | 0.014 | -0.002 | 0.031 | 0.042 | False |
| A3_router_profile_g17 | B1_single_all_values | vmatch_profile | 300 | 0.045 | 0.021 | 0.071 | 0.001 | True |
| A3_router_profile_g17 | B1_single_all_values | rougeL_multi | 300 | -0.000 | -0.014 | 0.013 | 0.485 | False |
| B2_always_care | B1_single_all_values | rtc_profile | 300 | 0.023 | 0.006 | 0.042 | 0.004 | True |
| B2_always_care | B1_single_all_values | vmatch_profile | 300 | -0.003 | -0.028 | 0.023 | 0.590 | False |
| B2_always_care | B1_single_all_values | rougeL_multi | 300 | 0.010 | -0.004 | 0.026 | 0.060 | False |
| B3_router_top1 | B1_single_all_values | rtc_profile | 300 | 0.020 | 0.004 | 0.037 | 0.009 | True |
| B3_router_top1 | B1_single_all_values | vmatch_profile | 300 | 0.009 | -0.015 | 0.033 | 0.234 | False |
| B3_router_top1 | B1_single_all_values | rougeL_multi | 300 | 0.006 | -0.007 | 0.020 | 0.192 | False |
| B4_router_g17 | B1_single_all_values | rtc_profile | 300 | 0.015 | 0.002 | 0.029 | 0.009 | True |
| B4_router_g17 | B1_single_all_values | vmatch_profile | 300 | 0.010 | -0.010 | 0.033 | 0.174 | False |
| B4_router_g17 | B1_single_all_values | rougeL_multi | 300 | 0.004 | -0.008 | 0.016 | 0.273 | False |
