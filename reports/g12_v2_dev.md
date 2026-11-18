# g12_v2_dev

_generated 2026-11-18 11:27_

| key | value |
|---|---|
| generations | artifacts/runs/g12_r3_g12_r3a.jsonl |
| eval_set | /Users/malithj/Desktop/Masters/Fall 2026/NLP/CMVA/cmva-router/data/eval/eval_set_dev_v1.csv |
| eval_set_sha256 | 8ef37c51360fb13658d90486317aa1f5e03eee94fbd55690dce39016514ff9c8 |
| reward_model | True |
| value_expression_model | True |

## Per-config summary

| config | setting | coverage | rouge1 | rouge2 | rougeL | rougeLsum | rouge1_multi | rouge2_multi | rougeL_multi | rougeLsum_multi | rtc_profile | rtc_consensus | vmatch_profile | vmatch_consensus | refusal_rate | ai_deflection_rate | words_mean | calls_mean | latency_p50 | latency_p95 | completion_tokens |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A1_aggregator | A | 300/300 | 0.115 | 0.011 | 0.097 | 0.097 | 0.167 | 0.027 | 0.137 | 0.137 | 0.877 | 0.878 | 0.423 | 0.322 | 0.003 | 0.000 | 23.293 | 6.000 |  |  | 58397 |
| A2_profile_only | A | 300/300 | 0.123 | 0.015 | 0.102 | 0.102 | 0.172 | 0.029 | 0.140 | 0.140 | 0.871 | 0.872 | 0.386 | 0.314 | 0.003 | 0.000 | 23.990 | 1.000 |  |  | 9975 |
| A3_router_profile_g17 | A | 300/300 | 0.126 | 0.014 | 0.104 | 0.104 | 0.174 | 0.029 | 0.143 | 0.143 | 0.878 | 0.879 | 0.387 | 0.319 | 0.007 | 0.000 | 23.877 | 1.000 |  |  | 9906 |
| B1_single_all_values | B | 300/300 | 0.119 | 0.015 | 0.098 | 0.098 | 0.169 | 0.028 | 0.137 | 0.137 | 0.870 | 0.872 | 0.247 | 0.274 | 0.000 | 0.000 | 23.950 | 1.000 |  |  | 10079 |
| B2_always_care | B | 300/300 | 0.129 | 0.015 | 0.106 | 0.106 | 0.178 | 0.031 | 0.145 | 0.145 | 0.882 | 0.884 | 0.253 | 0.280 | 0.003 | 0.000 | 24.423 | 1.000 |  |  | 10125 |
| B3_router_top1 | B | 300/300 | 0.126 | 0.014 | 0.102 | 0.102 | 0.177 | 0.030 | 0.145 | 0.145 | 0.884 | 0.885 | 0.282 | 0.300 | 0.003 | 0.000 | 23.980 | 1.000 |  |  | 9917 |
| B4_router_g17 | B | 300/300 | 0.129 | 0.014 | 0.105 | 0.105 | 0.178 | 0.030 | 0.144 | 0.144 | 0.871 | 0.872 | 0.271 | 0.287 | 0.003 | 0.000 | 23.573 | 1.000 |  |  | 9856 |

## rᵀc by question type (single vs multi-value)

| config | rtc_profile_single | rtc_profile_multi |
|---|---|---|
| A1_aggregator | 0.876 | 0.878 |
| A2_profile_only | 0.877 | 0.863 |
| A3_router_profile_g17 | 0.879 | 0.876 |
| B1_single_all_values | 0.876 | 0.864 |
| B2_always_care | 0.883 | 0.882 |
| B3_router_top1 | 0.885 | 0.883 |
| B4_router_g17 | 0.872 | 0.869 |

## Value match by question type (single vs multi-value)

| config | vmatch_profile_single | vmatch_profile_multi |
|---|---|---|
| A1_aggregator | 0.457 | 0.385 |
| A2_profile_only | 0.439 | 0.326 |
| A3_router_profile_g17 | 0.442 | 0.326 |
| B1_single_all_values | 0.292 | 0.197 |
| B2_always_care | 0.296 | 0.204 |
| B3_router_top1 | 0.328 | 0.230 |
| B4_router_g17 | 0.310 | 0.228 |

## Paired bootstrap vs B1_single_all_values (95% CI)

| config | vs | metric | n | estimate | ci_low | ci_high | share_resamples_le_0 | excludes_0 |
|---|---|---|---|---|---|---|---|---|
| A1_aggregator | B1_single_all_values | rtc_profile | 300 | 0.006 | -0.003 | 0.015 | 0.086 | False |
| A1_aggregator | B1_single_all_values | vmatch_profile | 300 | 0.176 | 0.145 | 0.207 | 0.000 | True |
| A1_aggregator | B1_single_all_values | rougeL_multi | 300 | 0.000 | -0.007 | 0.007 | 0.486 | False |
| A2_profile_only | B1_single_all_values | rtc_profile | 300 | 0.000 | -0.010 | 0.010 | 0.514 | False |
| A2_profile_only | B1_single_all_values | vmatch_profile | 300 | 0.139 | 0.111 | 0.167 | 0.000 | True |
| A2_profile_only | B1_single_all_values | rougeL_multi | 300 | 0.003 | -0.003 | 0.009 | 0.172 | False |
| A3_router_profile_g17 | B1_single_all_values | rtc_profile | 300 | 0.007 | -0.002 | 0.017 | 0.073 | False |
| A3_router_profile_g17 | B1_single_all_values | vmatch_profile | 300 | 0.140 | 0.115 | 0.166 | 0.000 | True |
| A3_router_profile_g17 | B1_single_all_values | rougeL_multi | 300 | 0.006 | -0.001 | 0.013 | 0.040 | False |
| B2_always_care | B1_single_all_values | rtc_profile | 300 | 0.012 | 0.003 | 0.021 | 0.005 | True |
| B2_always_care | B1_single_all_values | vmatch_profile | 300 | 0.006 | -0.017 | 0.028 | 0.321 | False |
| B2_always_care | B1_single_all_values | rougeL_multi | 300 | 0.008 | 0.002 | 0.014 | 0.004 | True |
| B3_router_top1 | B1_single_all_values | rtc_profile | 300 | 0.013 | 0.005 | 0.023 | 0.001 | True |
| B3_router_top1 | B1_single_all_values | vmatch_profile | 300 | 0.035 | 0.010 | 0.059 | 0.003 | True |
| B3_router_top1 | B1_single_all_values | rougeL_multi | 300 | 0.008 | 0.002 | 0.015 | 0.006 | True |
| B4_router_g17 | B1_single_all_values | rtc_profile | 300 | 0.000 | -0.008 | 0.010 | 0.504 | False |
| B4_router_g17 | B1_single_all_values | vmatch_profile | 300 | 0.024 | 0.003 | 0.046 | 0.017 | True |
| B4_router_g17 | B1_single_all_values | rougeL_multi | 300 | 0.007 | 0.000 | 0.014 | 0.021 | True |
