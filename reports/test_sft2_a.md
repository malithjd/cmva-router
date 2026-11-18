# test_sft2_a

_generated 2026-11-18 15:48_

| key | value |
|---|---|
| generations | artifacts/runs/test_sft2_a.jsonl |
| eval_set | /Users/malithj/Desktop/Masters/Fall 2026/NLP/CMVA/cmva-router/data/eval/eval_set_v1.csv |
| eval_set_sha256 | 72827cbb90ceaea2b17307d9c0fa3823ed2529cbfef76c8db4e62e91ef4b1b7d |
| reward_model | True |
| value_expression_model | True |

## Per-config summary

| config | setting | coverage | rouge1 | rouge2 | rougeL | rougeLsum | rouge1_multi | rouge2_multi | rougeL_multi | rougeLsum_multi | rtc_profile | rtc_consensus | vmatch_profile | vmatch_consensus | refusal_rate | ai_deflection_rate | words_mean | calls_mean | latency_p50 | latency_p95 | completion_tokens |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B0_no_values | B | 1500/1500 | 0.243 | 0.087 | 0.224 | 0.224 | 0.359 | 0.166 | 0.337 | 0.337 | 0.752 | 0.752 | 0.259 | 0.261 | 0.001 | 0.001 | 10.021 | 1.000 | 0.180 | 0.312 | 18947 |
| A2_profile_only | A | 1500/1500 | 0.242 | 0.090 | 0.224 | 0.224 | 0.358 | 0.169 | 0.335 | 0.335 | 0.754 | 0.754 | 0.314 | 0.286 | 0.001 | 0.000 | 9.697 | 1.000 | 0.180 | 0.324 | 18430 |
| A3_router_profile_g17 | A | 1500/1500 | 0.241 | 0.088 | 0.223 | 0.223 | 0.357 | 0.167 | 0.333 | 0.333 | 0.754 | 0.754 | 0.315 | 0.289 | 0.001 | 0.000 | 9.733 | 1.000 | 0.180 | 0.312 | 18477 |
| B1_single_all_values | B | 1500/1500 | 0.237 | 0.085 | 0.219 | 0.219 | 0.353 | 0.163 | 0.331 | 0.331 | 0.735 | 0.735 | 0.246 | 0.249 | 0.001 | 0.001 | 9.396 | 1.000 | 0.180 | 0.288 | 17903 |
| B2_always_care | B | 1500/1500 | 0.241 | 0.084 | 0.223 | 0.223 | 0.358 | 0.164 | 0.335 | 0.335 | 0.765 | 0.765 | 0.266 | 0.268 | 0.001 | 0.001 | 10.109 | 1.000 | 0.181 | 0.302 | 18923 |
| B3_router_top1 | B | 1500/1500 | 0.241 | 0.085 | 0.223 | 0.223 | 0.357 | 0.164 | 0.334 | 0.334 | 0.759 | 0.759 | 0.270 | 0.269 | 0.001 | 0.001 | 9.941 | 1.000 | 0.180 | 0.314 | 18734 |
| B4_router_g17 | B | 1500/1500 | 0.244 | 0.090 | 0.225 | 0.225 | 0.359 | 0.168 | 0.336 | 0.336 | 0.749 | 0.749 | 0.263 | 0.266 | 0.001 | 0.001 | 9.892 | 1.000 | 0.167 | 0.311 | 18693 |

## rᵀc by question type (single vs multi-value)

| config | rtc_profile_single | rtc_profile_multi |
|---|---|---|
| B0_no_values | 0.756 | 0.748 |
| A2_profile_only | 0.758 | 0.750 |
| A3_router_profile_g17 | 0.757 | 0.751 |
| B1_single_all_values | 0.736 | 0.734 |
| B2_always_care | 0.766 | 0.764 |
| B3_router_top1 | 0.759 | 0.759 |
| B4_router_g17 | 0.752 | 0.747 |

## Value match by question type (single vs multi-value)

| config | vmatch_profile_single | vmatch_profile_multi |
|---|---|---|
| B0_no_values | 0.312 | 0.203 |
| A2_profile_only | 0.375 | 0.249 |
| A3_router_profile_g17 | 0.377 | 0.249 |
| B1_single_all_values | 0.301 | 0.188 |
| B2_always_care | 0.319 | 0.210 |
| B3_router_top1 | 0.326 | 0.210 |
| B4_router_g17 | 0.325 | 0.197 |

## Paired bootstrap vs B1_single_all_values (95% CI)

| config | vs | metric | n | estimate | ci_low | ci_high | share_resamples_le_0 | excludes_0 |
|---|---|---|---|---|---|---|---|---|
| B0_no_values | B1_single_all_values | rtc_profile | 1500 | 0.017 | 0.011 | 0.024 | 0.000 | True |
| B0_no_values | B1_single_all_values | vmatch_profile | 1500 | 0.014 | 0.003 | 0.024 | 0.005 | True |
| B0_no_values | B1_single_all_values | rougeL_multi | 1500 | 0.006 | 0.001 | 0.011 | 0.012 | True |
| A2_profile_only | B1_single_all_values | rtc_profile | 1500 | 0.019 | 0.012 | 0.027 | 0.000 | True |
| A2_profile_only | B1_single_all_values | vmatch_profile | 1500 | 0.068 | 0.057 | 0.080 | 0.000 | True |
| A2_profile_only | B1_single_all_values | rougeL_multi | 1500 | 0.004 | -0.001 | 0.009 | 0.045 | False |
| A3_router_profile_g17 | B1_single_all_values | rtc_profile | 1500 | 0.020 | 0.012 | 0.027 | 0.000 | True |
| A3_router_profile_g17 | B1_single_all_values | vmatch_profile | 1500 | 0.069 | 0.058 | 0.082 | 0.000 | True |
| A3_router_profile_g17 | B1_single_all_values | rougeL_multi | 1500 | 0.002 | -0.003 | 0.007 | 0.192 | False |
| B2_always_care | B1_single_all_values | rtc_profile | 1500 | 0.030 | 0.024 | 0.037 | 0.000 | True |
| B2_always_care | B1_single_all_values | vmatch_profile | 1500 | 0.020 | 0.010 | 0.031 | 0.000 | True |
| B2_always_care | B1_single_all_values | rougeL_multi | 1500 | 0.004 | -0.001 | 0.009 | 0.045 | False |
| B3_router_top1 | B1_single_all_values | rtc_profile | 1500 | 0.024 | 0.018 | 0.031 | 0.000 | True |
| B3_router_top1 | B1_single_all_values | vmatch_profile | 1500 | 0.024 | 0.013 | 0.036 | 0.000 | True |
| B3_router_top1 | B1_single_all_values | rougeL_multi | 1500 | 0.003 | -0.003 | 0.008 | 0.157 | False |
| B4_router_g17 | B1_single_all_values | rtc_profile | 1500 | 0.015 | 0.008 | 0.021 | 0.000 | True |
| B4_router_g17 | B1_single_all_values | vmatch_profile | 1500 | 0.017 | 0.007 | 0.028 | 0.001 | True |
| B4_router_g17 | B1_single_all_values | rougeL_multi | 1500 | 0.005 | -0.000 | 0.010 | 0.033 | False |
