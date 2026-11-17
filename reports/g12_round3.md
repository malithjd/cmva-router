# g12_round3

_generated 2026-11-17 14:06_

| key | value |
|---|---|
| round | 3 |
| rule | D-035 |
| eval_set | /Users/malithj/Desktop/Masters/Fall 2026/NLP/CMVA/cmva-router/data/eval/eval_set_dev_v1.csv |

## Pooled over the configs (dev, 300 questions)

| version | vmatch_profile | rtc_profile | rougeL_multi | refusal | ai_deflection | over_words | words_mean | answers |
|---|---|---|---|---|---|---|---|---|
| v0 | 0.312 | 0.865 | 0.142 | 0.000 | 0.002 | 0.080 | 23.344 | 2100 |
| g12_r3a | 0.321 | 0.876 | 0.141 | 0.003 | 0.000 | 0.100 | 23.870 | 2100 |
| g12_r3b | 0.320 | 0.869 | 0.143 | 0.000 | 0.003 | 0.078 | 23.384 | 2100 |

## Candidates vs incumbent

| candidate | guard_refusal | guard_rouge | guard_length | vmatch_diff_estimate | vmatch_diff_ci_low | vmatch_diff_ci_high | vmatch_diff_excludes_0 | vmatch_diff_pairs |
|---|---|---|---|---|---|---|---|---|
| g12_r3a | True | True | True | 0.010 | 0.001 | 0.018 | True | 2100 |
| g12_r3b | True | True | True | 0.009 | 0.000 | 0.017 | True | 2100 |

## Decision

- **incumbent**: v0
- **winner**: g12_r3a
- **why**: best passing candidate; value-match gain CI excludes 0

## Per version and config

| version | config | vmatch_profile | rtc_profile | rougeL_multi | refusal | words_mean |
|---|---|---|---|---|---|---|
| v0 | A1_aggregator | 0.408 | 0.875 | 0.135 | 0.000 | 23.370 |
| v0 | A2_profile_only | 0.355 | 0.860 | 0.142 | 0.000 | 22.957 |
| v0 | A3_router_profile_g17 | 0.363 | 0.865 | 0.143 | 0.000 | 23.363 |
| v0 | B1_single_all_values | 0.244 | 0.852 | 0.143 | 0.000 | 22.583 |
| v0 | B2_always_care | 0.253 | 0.872 | 0.147 | 0.000 | 24.010 |
| v0 | B3_router_top1 | 0.283 | 0.869 | 0.144 | 0.000 | 23.617 |
| v0 | B4_router_g17 | 0.274 | 0.864 | 0.144 | 0.000 | 23.507 |
| g12_r3a | A1_aggregator | 0.423 | 0.877 | 0.137 | 0.003 | 23.293 |
| g12_r3a | A2_profile_only | 0.386 | 0.871 | 0.140 | 0.003 | 23.990 |
| g12_r3a | A3_router_profile_g17 | 0.387 | 0.878 | 0.143 | 0.007 | 23.877 |
| g12_r3a | B1_single_all_values | 0.247 | 0.870 | 0.137 | 0.000 | 23.950 |
| g12_r3a | B2_always_care | 0.253 | 0.882 | 0.145 | 0.003 | 24.423 |
| g12_r3a | B3_router_top1 | 0.282 | 0.884 | 0.145 | 0.003 | 23.980 |
| g12_r3a | B4_router_g17 | 0.271 | 0.871 | 0.144 | 0.003 | 23.573 |
| g12_r3b | A1_aggregator | 0.420 | 0.875 | 0.136 | 0.000 | 22.717 |
| g12_r3b | A2_profile_only | 0.384 | 0.865 | 0.142 | 0.000 | 23.223 |
| g12_r3b | A3_router_profile_g17 | 0.385 | 0.870 | 0.143 | 0.000 | 23.520 |
| g12_r3b | B1_single_all_values | 0.245 | 0.855 | 0.143 | 0.003 | 22.957 |
| g12_r3b | B2_always_care | 0.247 | 0.878 | 0.149 | 0.000 | 24.347 |
| g12_r3b | B3_router_top1 | 0.290 | 0.877 | 0.148 | 0.000 | 23.797 |
| g12_r3b | B4_router_g17 | 0.270 | 0.862 | 0.138 | 0.000 | 23.127 |
