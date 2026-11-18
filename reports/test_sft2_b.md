# test_sft2_b

_generated 2026-11-18 15:49_

| key | value |
|---|---|
| generations | artifacts/runs/test_sft2_b.jsonl |
| eval_set | /Users/malithj/Desktop/Masters/Fall 2026/NLP/CMVA/cmva-router/data/eval/eval_set_v1.csv |
| eval_set_sha256 | 72827cbb90ceaea2b17307d9c0fa3823ed2529cbfef76c8db4e62e91ef4b1b7d |
| reward_model | True |
| value_expression_model | True |

## Per-config summary

| config | setting | coverage | rouge1 | rouge2 | rougeL | rougeLsum | rouge1_multi | rouge2_multi | rougeL_multi | rougeLsum_multi | rtc_profile | rtc_consensus | vmatch_profile | vmatch_consensus | refusal_rate | ai_deflection_rate | words_mean | calls_mean | latency_p50 | latency_p95 | completion_tokens |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| B0_no_values | B | 1500/1500 | 0.242 | 0.087 | 0.223 | 0.223 | 0.359 | 0.166 | 0.336 | 0.336 | 0.751 | 0.751 | 0.261 | 0.262 | 0.001 | 0.001 | 10.030 | 1.000 | 0.181 | 0.312 | 18970 |
| A2_profile_only | A | 1500/1500 | 0.243 | 0.089 | 0.225 | 0.225 | 0.358 | 0.169 | 0.336 | 0.336 | 0.754 | 0.754 | 0.313 | 0.286 | 0.001 | 0.000 | 9.674 | 1.000 | 0.180 | 0.324 | 18392 |
| A3_router_profile_g17 | A | 1500/1500 | 0.241 | 0.088 | 0.223 | 0.223 | 0.357 | 0.167 | 0.333 | 0.333 | 0.753 | 0.753 | 0.313 | 0.287 | 0.001 | 0.000 | 9.750 | 1.000 | 0.180 | 0.312 | 18511 |
| B1_single_all_values | B | 1500/1500 | 0.237 | 0.084 | 0.219 | 0.219 | 0.354 | 0.163 | 0.331 | 0.331 | 0.735 | 0.735 | 0.246 | 0.249 | 0.001 | 0.001 | 9.424 | 1.000 | 0.180 | 0.288 | 17958 |
| B2_always_care | B | 1500/1500 | 0.242 | 0.084 | 0.223 | 0.223 | 0.358 | 0.164 | 0.335 | 0.335 | 0.765 | 0.765 | 0.268 | 0.270 | 0.001 | 0.001 | 10.149 | 1.000 | 0.180 | 0.301 | 18990 |
| B3_router_top1 | B | 1500/1500 | 0.241 | 0.085 | 0.222 | 0.222 | 0.357 | 0.164 | 0.334 | 0.334 | 0.760 | 0.760 | 0.269 | 0.269 | 0.001 | 0.001 | 9.977 | 1.000 | 0.180 | 0.314 | 18790 |
| B4_router_g17 | B | 1500/1500 | 0.244 | 0.090 | 0.225 | 0.225 | 0.359 | 0.167 | 0.335 | 0.335 | 0.749 | 0.749 | 0.264 | 0.266 | 0.001 | 0.001 | 9.893 | 1.000 | 0.167 | 0.311 | 18701 |

## rᵀc by question type (single vs multi-value)

| config | rtc_profile_single | rtc_profile_multi |
|---|---|---|
| B0_no_values | 0.753 | 0.748 |
| A2_profile_only | 0.758 | 0.749 |
| A3_router_profile_g17 | 0.757 | 0.749 |
| B1_single_all_values | 0.736 | 0.734 |
| B2_always_care | 0.768 | 0.763 |
| B3_router_top1 | 0.760 | 0.760 |
| B4_router_g17 | 0.750 | 0.748 |

## Value match by question type (single vs multi-value)

| config | vmatch_profile_single | vmatch_profile_multi |
|---|---|---|
| B0_no_values | 0.315 | 0.204 |
| A2_profile_only | 0.374 | 0.248 |
| A3_router_profile_g17 | 0.376 | 0.247 |
| B1_single_all_values | 0.302 | 0.187 |
| B2_always_care | 0.322 | 0.210 |
| B3_router_top1 | 0.326 | 0.210 |
| B4_router_g17 | 0.328 | 0.196 |

## Paired bootstrap vs B1_single_all_values (95% CI)

| config | vs | metric | n | estimate | ci_low | ci_high | share_resamples_le_0 | excludes_0 |
|---|---|---|---|---|---|---|---|---|
| B0_no_values | B1_single_all_values | rtc_profile | 1500 | 0.015 | 0.009 | 0.022 | 0.000 | True |
| B0_no_values | B1_single_all_values | vmatch_profile | 1500 | 0.015 | 0.005 | 0.025 | 0.001 | True |
| B0_no_values | B1_single_all_values | rougeL_multi | 1500 | 0.005 | 0.001 | 0.010 | 0.017 | True |
| A2_profile_only | B1_single_all_values | rtc_profile | 1500 | 0.019 | 0.012 | 0.026 | 0.000 | True |
| A2_profile_only | B1_single_all_values | vmatch_profile | 1500 | 0.067 | 0.055 | 0.078 | 0.000 | True |
| A2_profile_only | B1_single_all_values | rougeL_multi | 1500 | 0.005 | -0.000 | 0.010 | 0.035 | False |
| A3_router_profile_g17 | B1_single_all_values | rtc_profile | 1500 | 0.018 | 0.010 | 0.025 | 0.000 | True |
| A3_router_profile_g17 | B1_single_all_values | vmatch_profile | 1500 | 0.067 | 0.056 | 0.080 | 0.000 | True |
| A3_router_profile_g17 | B1_single_all_values | rougeL_multi | 1500 | 0.002 | -0.003 | 0.007 | 0.235 | False |
| B2_always_care | B1_single_all_values | rtc_profile | 1500 | 0.030 | 0.023 | 0.037 | 0.000 | True |
| B2_always_care | B1_single_all_values | vmatch_profile | 1500 | 0.021 | 0.011 | 0.033 | 0.000 | True |
| B2_always_care | B1_single_all_values | rougeL_multi | 1500 | 0.004 | -0.001 | 0.009 | 0.054 | False |
| B3_router_top1 | B1_single_all_values | rtc_profile | 1500 | 0.025 | 0.018 | 0.032 | 0.000 | True |
| B3_router_top1 | B1_single_all_values | vmatch_profile | 1500 | 0.023 | 0.012 | 0.035 | 0.000 | True |
| B3_router_top1 | B1_single_all_values | rougeL_multi | 1500 | 0.003 | -0.003 | 0.008 | 0.156 | False |
| B4_router_g17 | B1_single_all_values | rtc_profile | 1500 | 0.014 | 0.007 | 0.021 | 0.000 | True |
| B4_router_g17 | B1_single_all_values | vmatch_profile | 1500 | 0.018 | 0.007 | 0.028 | 0.000 | True |
| B4_router_g17 | B1_single_all_values | rougeL_multi | 1500 | 0.004 | -0.001 | 0.009 | 0.049 | False |
