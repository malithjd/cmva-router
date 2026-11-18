# dev_sft2

_generated 2026-11-18 13:26_

| key | value |
|---|---|
| generations | artifacts/runs/dev_sft2.jsonl |
| eval_set | /Users/malithj/Desktop/Masters/Fall 2026/NLP/CMVA/cmva-router/data/eval/eval_set_dev_v1.csv |
| eval_set_sha256 | 8ef37c51360fb13658d90486317aa1f5e03eee94fbd55690dce39016514ff9c8 |
| reward_model | True |
| value_expression_model | True |

## Per-config summary

| config | setting | coverage | rouge1 | rouge2 | rougeL | rougeLsum | rouge1_multi | rouge2_multi | rougeL_multi | rougeLsum_multi | rtc_profile | rtc_consensus | vmatch_profile | vmatch_consensus | refusal_rate | ai_deflection_rate | words_mean | calls_mean | latency_p50 | latency_p95 | completion_tokens |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B0_no_values | B | 300/300 | 0.268 | 0.108 | 0.250 | 0.250 | 0.370 | 0.174 | 0.342 | 0.342 | 0.755 | 0.756 | 0.239 | 0.260 | 0.003 | 0.000 | 9.933 | 1.000 |  |  | 3748 |
| A2_profile_only | A | 300/300 | 0.271 | 0.109 | 0.252 | 0.252 | 0.372 | 0.181 | 0.347 | 0.347 | 0.748 | 0.748 | 0.286 | 0.271 | 0.000 | 0.000 | 9.767 | 1.000 |  |  | 3688 |
| A3_router_profile_g17 | A | 300/300 | 0.273 | 0.112 | 0.254 | 0.254 | 0.370 | 0.177 | 0.345 | 0.345 | 0.744 | 0.745 | 0.283 | 0.266 | 0.000 | 0.000 | 9.763 | 1.000 |  |  | 3693 |
| B1_single_all_values | B | 300/300 | 0.259 | 0.100 | 0.243 | 0.243 | 0.365 | 0.168 | 0.344 | 0.344 | 0.732 | 0.733 | 0.218 | 0.247 | 0.003 | 0.000 | 9.260 | 1.000 |  |  | 3517 |
| B2_always_care | B | 300/300 | 0.269 | 0.103 | 0.249 | 0.249 | 0.376 | 0.176 | 0.347 | 0.347 | 0.762 | 0.762 | 0.220 | 0.254 | 0.000 | 0.000 | 10.180 | 1.000 |  |  | 3795 |
| B3_router_top1 | B | 300/300 | 0.267 | 0.105 | 0.248 | 0.248 | 0.373 | 0.172 | 0.343 | 0.343 | 0.756 | 0.756 | 0.234 | 0.257 | 0.000 | 0.000 | 9.847 | 1.000 |  |  | 3706 |
| B4_router_g17 | B | 300/300 | 0.261 | 0.103 | 0.242 | 0.242 | 0.365 | 0.173 | 0.341 | 0.341 | 0.743 | 0.743 | 0.244 | 0.259 | 0.000 | 0.000 | 9.773 | 1.000 |  |  | 3685 |

## rᵀc by question type (single vs multi-value)

| config | rtc_profile_single | rtc_profile_multi |
|---|---|---|
| B0_no_values | 0.767 | 0.741 |
| A2_profile_only | 0.764 | 0.729 |
| A3_router_profile_g17 | 0.755 | 0.733 |
| B1_single_all_values | 0.747 | 0.716 |
| B2_always_care | 0.770 | 0.754 |
| B3_router_top1 | 0.764 | 0.746 |
| B4_router_g17 | 0.760 | 0.725 |

## Value match by question type (single vs multi-value)

| config | vmatch_profile_single | vmatch_profile_multi |
|---|---|---|
| B0_no_values | 0.282 | 0.190 |
| A2_profile_only | 0.330 | 0.236 |
| A3_router_profile_g17 | 0.327 | 0.235 |
| B1_single_all_values | 0.259 | 0.172 |
| B2_always_care | 0.241 | 0.197 |
| B3_router_top1 | 0.276 | 0.186 |
| B4_router_g17 | 0.280 | 0.202 |

## Paired bootstrap vs B1_single_all_values (95% CI)

| config | vs | metric | n | estimate | ci_low | ci_high | share_resamples_le_0 | excludes_0 |
|---|---|---|---|---|---|---|---|---|
| B0_no_values | B1_single_all_values | rtc_profile | 300 | 0.022 | 0.008 | 0.038 | 0.001 | True |
| B0_no_values | B1_single_all_values | vmatch_profile | 300 | 0.020 | -0.004 | 0.043 | 0.051 | False |
| B0_no_values | B1_single_all_values | rougeL_multi | 300 | -0.002 | -0.013 | 0.009 | 0.625 | False |
| A2_profile_only | B1_single_all_values | rtc_profile | 300 | 0.015 | -0.001 | 0.033 | 0.039 | False |
| A2_profile_only | B1_single_all_values | vmatch_profile | 300 | 0.068 | 0.040 | 0.096 | 0.000 | True |
| A2_profile_only | B1_single_all_values | rougeL_multi | 300 | 0.003 | -0.008 | 0.016 | 0.311 | False |
| A3_router_profile_g17 | B1_single_all_values | rtc_profile | 300 | 0.012 | -0.004 | 0.029 | 0.082 | False |
| A3_router_profile_g17 | B1_single_all_values | vmatch_profile | 300 | 0.065 | 0.037 | 0.094 | 0.000 | True |
| A3_router_profile_g17 | B1_single_all_values | rougeL_multi | 300 | 0.002 | -0.011 | 0.014 | 0.404 | False |
| B2_always_care | B1_single_all_values | rtc_profile | 300 | 0.030 | 0.013 | 0.049 | 0.000 | True |
| B2_always_care | B1_single_all_values | vmatch_profile | 300 | 0.002 | -0.024 | 0.026 | 0.446 | False |
| B2_always_care | B1_single_all_values | rougeL_multi | 300 | 0.003 | -0.010 | 0.017 | 0.325 | False |
| B3_router_top1 | B1_single_all_values | rtc_profile | 300 | 0.023 | 0.006 | 0.041 | 0.003 | True |
| B3_router_top1 | B1_single_all_values | vmatch_profile | 300 | 0.015 | -0.010 | 0.040 | 0.114 | False |
| B3_router_top1 | B1_single_all_values | rougeL_multi | 300 | -0.001 | -0.014 | 0.012 | 0.546 | False |
| B4_router_g17 | B1_single_all_values | rtc_profile | 300 | 0.011 | -0.004 | 0.026 | 0.078 | False |
| B4_router_g17 | B1_single_all_values | vmatch_profile | 300 | 0.025 | -0.001 | 0.050 | 0.029 | False |
| B4_router_g17 | B1_single_all_values | rougeL_multi | 300 | -0.003 | -0.015 | 0.009 | 0.678 | False |
