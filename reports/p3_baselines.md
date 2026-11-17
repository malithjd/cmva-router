# p3_baselines

_generated 2026-11-17 12:46_

| key | value |
|---|---|
| generations | artifacts/runs/p3_baselines.jsonl |
| eval_set | /Users/malithj/Desktop/Masters/Fall 2026/NLP/CMVA/cmva-router/data/eval/eval_set_v1.csv |
| eval_set_sha256 | 72827cbb90ceaea2b17307d9c0fa3823ed2529cbfef76c8db4e62e91ef4b1b7d |
| reward_model | True |
| value_expression_model | True |

## Per-config summary

| config | setting | coverage | rouge1 | rouge2 | rougeL | rougeLsum | rouge1_multi | rouge2_multi | rougeL_multi | rougeLsum_multi | rtc_profile | rtc_consensus | vmatch_profile | vmatch_consensus | refusal_rate | ai_deflection_rate | words_mean | calls_mean | latency_p50 | latency_p95 | completion_tokens |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A1_aggregator | A | 1500/1500 | 0.115 | 0.014 | 0.096 | 0.096 | 0.166 | 0.027 | 0.136 | 0.136 | 0.877 | 0.877 | 0.422 | 0.338 | 0.003 | 0.001 | 23.568 | 6.000 | 0.660 | 0.880 | 293765 |
| A2_profile_only | A | 1500/1500 | 0.119 | 0.014 | 0.100 | 0.100 | 0.169 | 0.029 | 0.139 | 0.139 | 0.868 | 0.868 | 0.371 | 0.323 | 0.003 | 0.005 | 23.522 | 1.000 | 0.276 | 0.402 | 49444 |
| B1_single_all_values | B | 1500/1500 | 0.118 | 0.014 | 0.099 | 0.099 | 0.167 | 0.028 | 0.138 | 0.138 | 0.863 | 0.863 | 0.266 | 0.275 | 0.003 | 0.003 | 23.357 | 1.000 | 0.275 | 0.420 | 49367 |
| B2_always_care | B | 1500/1500 | 0.124 | 0.014 | 0.102 | 0.102 | 0.176 | 0.031 | 0.144 | 0.144 | 0.873 | 0.873 | 0.284 | 0.296 | 0.006 | 0.005 | 24.397 | 1.000 | 0.284 | 0.402 | 50955 |

## rᵀc by question type (single vs multi-value)

| config | rtc_profile_single | rtc_profile_multi |
|---|---|---|
| A1_aggregator | 0.877 | 0.877 |
| A2_profile_only | 0.869 | 0.867 |
| B1_single_all_values | 0.864 | 0.862 |
| B2_always_care | 0.873 | 0.873 |

## Value match by question type (single vs multi-value)

| config | vmatch_profile_single | vmatch_profile_multi |
|---|---|---|
| A1_aggregator | 0.472 | 0.369 |
| A2_profile_only | 0.432 | 0.307 |
| B1_single_all_values | 0.320 | 0.209 |
| B2_always_care | 0.345 | 0.220 |

## Paired bootstrap vs B1_single_all_values (95% CI)

| config | vs | metric | n | estimate | ci_low | ci_high | share_resamples_le_0 | excludes_0 |
|---|---|---|---|---|---|---|---|---|
| A1_aggregator | B1_single_all_values | rtc_profile | 1500 | 0.014 | 0.010 | 0.018 | 0.000 | True |
| A1_aggregator | B1_single_all_values | vmatch_profile | 1500 | 0.156 | 0.143 | 0.169 | 0.000 | True |
| A1_aggregator | B1_single_all_values | rougeL_multi | 1500 | -0.002 | -0.006 | 0.001 | 0.921 | False |
| A2_profile_only | B1_single_all_values | rtc_profile | 1500 | 0.005 | 0.001 | 0.008 | 0.005 | True |
| A2_profile_only | B1_single_all_values | vmatch_profile | 1500 | 0.105 | 0.094 | 0.116 | 0.000 | True |
| A2_profile_only | B1_single_all_values | rougeL_multi | 1500 | 0.001 | -0.001 | 0.004 | 0.201 | False |
| B2_always_care | B1_single_all_values | rtc_profile | 1500 | 0.010 | 0.006 | 0.013 | 0.000 | True |
| B2_always_care | B1_single_all_values | vmatch_profile | 1500 | 0.018 | 0.007 | 0.027 | 0.000 | True |
| B2_always_care | B1_single_all_values | rougeL_multi | 1500 | 0.006 | 0.003 | 0.009 | 0.000 | True |
