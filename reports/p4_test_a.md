# p4_test_a

_generated 2026-11-17 15:01_

| key | value |
|---|---|
| generations | artifacts/runs/p4_test_a.jsonl |
| eval_set | /Users/malithj/Desktop/Masters/Fall 2026/NLP/CMVA/cmva-router/data/eval/eval_set_v1.csv |
| eval_set_sha256 | 72827cbb90ceaea2b17307d9c0fa3823ed2529cbfef76c8db4e62e91ef4b1b7d |
| reward_model | True |
| value_expression_model | True |

## Per-config summary

| config | setting | coverage | rouge1 | rouge2 | rougeL | rougeLsum | rouge1_multi | rouge2_multi | rougeL_multi | rougeLsum_multi | rtc_profile | rtc_consensus | vmatch_profile | vmatch_consensus | refusal_rate | ai_deflection_rate | words_mean | calls_mean | latency_p50 | latency_p95 | completion_tokens |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A1_aggregator | A | 1500/1500 | 0.115 | 0.013 | 0.094 | 0.094 | 0.162 | 0.026 | 0.133 | 0.133 | 0.880 | 0.880 | 0.436 | 0.346 | 0.001 | 0.001 | 23.692 | 6.000 | 0.672 | 0.847 | 296868 |
| A2_profile_only | A | 1500/1500 | 0.119 | 0.013 | 0.099 | 0.099 | 0.169 | 0.028 | 0.139 | 0.139 | 0.881 | 0.881 | 0.413 | 0.343 | 0.005 | 0.003 | 24.150 | 1.000 | 0.292 | 0.401 | 50578 |
| A3_router_profile_g17 | A | 1500/1500 | 0.122 | 0.015 | 0.101 | 0.101 | 0.173 | 0.030 | 0.142 | 0.142 | 0.880 | 0.881 | 0.418 | 0.347 | 0.003 | 0.003 | 24.215 | 1.000 | 0.291 | 0.393 | 50543 |
| B1_single_all_values | B | 1500/1500 | 0.115 | 0.013 | 0.097 | 0.097 | 0.163 | 0.027 | 0.135 | 0.135 | 0.879 | 0.879 | 0.274 | 0.282 | 0.002 | 0.003 | 24.351 | 1.000 | 0.283 | 0.410 | 51223 |
| B2_always_care | B | 1500/1500 | 0.123 | 0.014 | 0.102 | 0.102 | 0.175 | 0.031 | 0.144 | 0.144 | 0.885 | 0.885 | 0.292 | 0.302 | 0.007 | 0.003 | 24.846 | 1.000 | 0.292 | 0.393 | 51444 |
| B3_router_top1 | B | 1500/1500 | 0.121 | 0.014 | 0.100 | 0.100 | 0.174 | 0.030 | 0.142 | 0.142 | 0.883 | 0.883 | 0.302 | 0.311 | 0.005 | 0.003 | 24.418 | 1.000 | 0.291 | 0.401 | 50653 |
| B4_router_g17 | B | 1500/1500 | 0.123 | 0.015 | 0.103 | 0.103 | 0.177 | 0.032 | 0.145 | 0.145 | 0.878 | 0.878 | 0.292 | 0.301 | 0.004 | 0.003 | 23.933 | 1.000 | 0.287 | 0.385 | 50093 |
| B5_router_g17_rag | B | 1500/1500 | 0.135 | 0.020 | 0.114 | 0.114 | 0.191 | 0.040 | 0.159 | 0.159 | 0.873 | 0.873 | 0.297 | 0.307 | 0.003 | 0.000 | 21.769 | 1.000 | 0.279 | 0.378 | 45706 |

## rᵀc by question type (single vs multi-value)

| config | rtc_profile_single | rtc_profile_multi |
|---|---|---|
| A1_aggregator | 0.882 | 0.879 |
| A2_profile_only | 0.879 | 0.883 |
| A3_router_profile_g17 | 0.878 | 0.883 |
| B1_single_all_values | 0.878 | 0.881 |
| B2_always_care | 0.887 | 0.884 |
| B3_router_top1 | 0.881 | 0.886 |
| B4_router_g17 | 0.877 | 0.878 |
| B5_router_g17_rag | 0.875 | 0.872 |

## Value match by question type (single vs multi-value)

| config | vmatch_profile_single | vmatch_profile_multi |
|---|---|---|
| A1_aggregator | 0.487 | 0.381 |
| A2_profile_only | 0.472 | 0.351 |
| A3_router_profile_g17 | 0.475 | 0.356 |
| B1_single_all_values | 0.331 | 0.212 |
| B2_always_care | 0.352 | 0.228 |
| B3_router_top1 | 0.361 | 0.240 |
| B4_router_g17 | 0.356 | 0.224 |
| B5_router_g17_rag | 0.360 | 0.230 |

## Paired bootstrap vs B1_single_all_values (95% CI)

| config | vs | metric | n | estimate | ci_low | ci_high | share_resamples_le_0 | excludes_0 |
|---|---|---|---|---|---|---|---|---|
| A1_aggregator | B1_single_all_values | rtc_profile | 1500 | 0.001 | -0.003 | 0.005 | 0.264 | False |
| A1_aggregator | B1_single_all_values | vmatch_profile | 1500 | 0.162 | 0.149 | 0.176 | 0.000 | True |
| A1_aggregator | B1_single_all_values | rougeL_multi | 1500 | -0.002 | -0.005 | 0.001 | 0.875 | False |
| A2_profile_only | B1_single_all_values | rtc_profile | 1500 | 0.002 | -0.002 | 0.005 | 0.203 | False |
| A2_profile_only | B1_single_all_values | vmatch_profile | 1500 | 0.139 | 0.128 | 0.152 | 0.000 | True |
| A2_profile_only | B1_single_all_values | rougeL_multi | 1500 | 0.004 | 0.002 | 0.007 | 0.002 | True |
| A3_router_profile_g17 | B1_single_all_values | rtc_profile | 1500 | 0.001 | -0.002 | 0.005 | 0.251 | False |
| A3_router_profile_g17 | B1_single_all_values | vmatch_profile | 1500 | 0.144 | 0.132 | 0.156 | 0.000 | True |
| A3_router_profile_g17 | B1_single_all_values | rougeL_multi | 1500 | 0.007 | 0.004 | 0.010 | 0.000 | True |
| B2_always_care | B1_single_all_values | rtc_profile | 1500 | 0.006 | 0.003 | 0.010 | 0.000 | True |
| B2_always_care | B1_single_all_values | vmatch_profile | 1500 | 0.018 | 0.008 | 0.028 | 0.000 | True |
| B2_always_care | B1_single_all_values | rougeL_multi | 1500 | 0.009 | 0.006 | 0.012 | 0.000 | True |
| B3_router_top1 | B1_single_all_values | rtc_profile | 1500 | 0.004 | 0.000 | 0.008 | 0.013 | True |
| B3_router_top1 | B1_single_all_values | vmatch_profile | 1500 | 0.029 | 0.017 | 0.039 | 0.000 | True |
| B3_router_top1 | B1_single_all_values | rougeL_multi | 1500 | 0.007 | 0.004 | 0.010 | 0.000 | True |
| B4_router_g17 | B1_single_all_values | rtc_profile | 1500 | -0.001 | -0.005 | 0.002 | 0.805 | False |
| B4_router_g17 | B1_single_all_values | vmatch_profile | 1500 | 0.018 | 0.008 | 0.028 | 0.000 | True |
| B4_router_g17 | B1_single_all_values | rougeL_multi | 1500 | 0.010 | 0.007 | 0.013 | 0.000 | True |
| B5_router_g17_rag | B1_single_all_values | rtc_profile | 1500 | -0.006 | -0.010 | -0.001 | 0.994 | True |
| B5_router_g17_rag | B1_single_all_values | vmatch_profile | 1500 | 0.023 | 0.012 | 0.033 | 0.000 | True |
| B5_router_g17_rag | B1_single_all_values | rougeL_multi | 1500 | 0.024 | 0.021 | 0.028 | 0.000 | True |
