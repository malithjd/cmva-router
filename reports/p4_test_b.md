# p4_test_b

_generated 2026-11-17 15:22_

| key | value |
|---|---|
| generations | artifacts/runs/p4_test_b.jsonl |
| eval_set | /Users/malithj/Desktop/Masters/Fall 2026/NLP/CMVA/cmva-router/data/eval/eval_set_v1.csv |
| eval_set_sha256 | 72827cbb90ceaea2b17307d9c0fa3823ed2529cbfef76c8db4e62e91ef4b1b7d |
| reward_model | True |
| value_expression_model | True |

## Per-config summary

| config | setting | coverage | rouge1 | rouge2 | rougeL | rougeLsum | rouge1_multi | rouge2_multi | rougeL_multi | rougeLsum_multi | rtc_profile | rtc_consensus | vmatch_profile | vmatch_consensus | refusal_rate | ai_deflection_rate | words_mean | calls_mean | latency_p50 | latency_p95 | completion_tokens |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| A1_aggregator | A | 1500/1500 | 0.114 | 0.013 | 0.094 | 0.094 | 0.162 | 0.026 | 0.133 | 0.133 | 0.880 | 0.880 | 0.441 | 0.348 | 0.002 | 0.001 | 23.717 | 6.000 | 0.675 | 0.848 | 296911 |
| A2_profile_only | A | 1500/1500 | 0.119 | 0.014 | 0.099 | 0.099 | 0.169 | 0.028 | 0.139 | 0.139 | 0.879 | 0.879 | 0.411 | 0.342 | 0.004 | 0.003 | 24.153 | 1.000 | 0.294 | 0.396 | 50601 |
| A3_router_profile_g17 | A | 1500/1500 | 0.121 | 0.015 | 0.101 | 0.101 | 0.173 | 0.030 | 0.142 | 0.142 | 0.880 | 0.880 | 0.419 | 0.347 | 0.003 | 0.003 | 24.170 | 1.000 | 0.294 | 0.395 | 50465 |
| B1_single_all_values | B | 1500/1500 | 0.115 | 0.013 | 0.096 | 0.096 | 0.163 | 0.027 | 0.135 | 0.135 | 0.878 | 0.878 | 0.272 | 0.280 | 0.001 | 0.003 | 24.242 | 1.000 | 0.294 | 0.404 | 51018 |
| B2_always_care | B | 1500/1500 | 0.123 | 0.014 | 0.102 | 0.102 | 0.175 | 0.031 | 0.143 | 0.143 | 0.885 | 0.885 | 0.292 | 0.303 | 0.007 | 0.004 | 24.849 | 1.000 | 0.299 | 0.395 | 51380 |
| B3_router_top1 | B | 1500/1500 | 0.122 | 0.014 | 0.101 | 0.101 | 0.174 | 0.030 | 0.142 | 0.142 | 0.883 | 0.883 | 0.304 | 0.312 | 0.005 | 0.003 | 24.440 | 1.000 | 0.294 | 0.396 | 50709 |
| B4_router_g17 | B | 1500/1500 | 0.123 | 0.015 | 0.103 | 0.104 | 0.176 | 0.032 | 0.145 | 0.145 | 0.877 | 0.877 | 0.293 | 0.302 | 0.005 | 0.002 | 23.878 | 1.000 | 0.287 | 0.378 | 49950 |
| B5_router_g17_rag | B | 1500/1500 | 0.135 | 0.020 | 0.114 | 0.114 | 0.190 | 0.040 | 0.159 | 0.159 | 0.874 | 0.874 | 0.294 | 0.306 | 0.003 | 0.000 | 21.783 | 1.000 | 0.280 | 0.380 | 45693 |

## rᵀc by question type (single vs multi-value)

| config | rtc_profile_single | rtc_profile_multi |
|---|---|---|
| A1_aggregator | 0.882 | 0.879 |
| A2_profile_only | 0.877 | 0.882 |
| A3_router_profile_g17 | 0.878 | 0.881 |
| B1_single_all_values | 0.877 | 0.878 |
| B2_always_care | 0.885 | 0.886 |
| B3_router_top1 | 0.882 | 0.885 |
| B4_router_g17 | 0.877 | 0.878 |
| B5_router_g17_rag | 0.876 | 0.871 |

## Value match by question type (single vs multi-value)

| config | vmatch_profile_single | vmatch_profile_multi |
|---|---|---|
| A1_aggregator | 0.487 | 0.391 |
| A2_profile_only | 0.468 | 0.350 |
| A3_router_profile_g17 | 0.477 | 0.357 |
| B1_single_all_values | 0.332 | 0.210 |
| B2_always_care | 0.350 | 0.231 |
| B3_router_top1 | 0.361 | 0.243 |
| B4_router_g17 | 0.355 | 0.227 |
| B5_router_g17_rag | 0.356 | 0.229 |

## Paired bootstrap vs B1_single_all_values (95% CI)

| config | vs | metric | n | estimate | ci_low | ci_high | share_resamples_le_0 | excludes_0 |
|---|---|---|---|---|---|---|---|---|
| A1_aggregator | B1_single_all_values | rtc_profile | 1500 | 0.002 | -0.001 | 0.006 | 0.103 | False |
| A1_aggregator | B1_single_all_values | vmatch_profile | 1500 | 0.168 | 0.155 | 0.182 | 0.000 | True |
| A1_aggregator | B1_single_all_values | rougeL_multi | 1500 | -0.002 | -0.005 | 0.002 | 0.854 | False |
| A2_profile_only | B1_single_all_values | rtc_profile | 1500 | 0.002 | -0.002 | 0.005 | 0.193 | False |
| A2_profile_only | B1_single_all_values | vmatch_profile | 1500 | 0.138 | 0.126 | 0.151 | 0.000 | True |
| A2_profile_only | B1_single_all_values | rougeL_multi | 1500 | 0.004 | 0.002 | 0.007 | 0.001 | True |
| A3_router_profile_g17 | B1_single_all_values | rtc_profile | 1500 | 0.002 | -0.002 | 0.005 | 0.164 | False |
| A3_router_profile_g17 | B1_single_all_values | vmatch_profile | 1500 | 0.146 | 0.135 | 0.159 | 0.000 | True |
| A3_router_profile_g17 | B1_single_all_values | rougeL_multi | 1500 | 0.007 | 0.004 | 0.010 | 0.000 | True |
| B2_always_care | B1_single_all_values | rtc_profile | 1500 | 0.007 | 0.004 | 0.011 | 0.000 | True |
| B2_always_care | B1_single_all_values | vmatch_profile | 1500 | 0.020 | 0.010 | 0.031 | 0.000 | True |
| B2_always_care | B1_single_all_values | rougeL_multi | 1500 | 0.008 | 0.005 | 0.012 | 0.000 | True |
| B3_router_top1 | B1_single_all_values | rtc_profile | 1500 | 0.006 | 0.002 | 0.009 | 0.000 | True |
| B3_router_top1 | B1_single_all_values | vmatch_profile | 1500 | 0.031 | 0.019 | 0.042 | 0.000 | True |
| B3_router_top1 | B1_single_all_values | rougeL_multi | 1500 | 0.008 | 0.005 | 0.011 | 0.000 | True |
| B4_router_g17 | B1_single_all_values | rtc_profile | 1500 | -0.001 | -0.004 | 0.003 | 0.639 | False |
| B4_router_g17 | B1_single_all_values | vmatch_profile | 1500 | 0.020 | 0.010 | 0.030 | 0.000 | True |
| B4_router_g17 | B1_single_all_values | rougeL_multi | 1500 | 0.010 | 0.008 | 0.013 | 0.000 | True |
| B5_router_g17_rag | B1_single_all_values | rtc_profile | 1500 | -0.004 | -0.009 | 0.000 | 0.967 | False |
| B5_router_g17_rag | B1_single_all_values | vmatch_profile | 1500 | 0.022 | 0.012 | 0.032 | 0.000 | True |
| B5_router_g17_rag | B1_single_all_values | rougeL_multi | 1500 | 0.025 | 0.021 | 0.028 | 0.000 | True |
