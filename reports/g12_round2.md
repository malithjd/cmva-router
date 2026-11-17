# g12_round2

_generated 2026-11-17 13:54_

| key | value |
|---|---|
| round | 2 |
| rule | D-035 |
| eval_set | /Users/malithj/Desktop/Masters/Fall 2026/NLP/CMVA/cmva-router/data/eval/eval_set_dev_v1.csv |

## Pooled over the configs (dev, 300 questions)

| version | vmatch_profile | rtc_profile | rougeL_multi | refusal | ai_deflection | over_words | words_mean | answers |
|---|---|---|---|---|---|---|---|---|
| v0 | 0.312 | 0.866 | 0.143 | 0.000 | 0.002 | 0.080 | 23.270 | 2100 |
| g12_r2a | 0.308 | 0.855 | 0.144 | 0.003 | 0.005 | 0.100 | 23.935 | 2100 |
| g12_r2b | 0.311 | 0.864 | 0.146 | 0.005 | 0.003 | 0.084 | 23.400 | 2100 |

## Candidates vs incumbent

| candidate | guard_refusal | guard_rouge | guard_length | vmatch_diff_estimate | vmatch_diff_ci_low | vmatch_diff_ci_high | vmatch_diff_excludes_0 | vmatch_diff_pairs |
|---|---|---|---|---|---|---|---|---|
| g12_r2a | True | True | True | -0.004 | -0.013 | 0.005 | False | 2100 |
| g12_r2b | True | True | True | -0.001 | -0.010 | 0.008 | False | 2100 |

## Decision

- **incumbent**: v0
- **winner**: v0
- **why**: best passing candidate g12_r2b: value-match gain CI includes 0 (or is negative) -> incumbent stays

## Per version and config

| version | config | vmatch_profile | rtc_profile | rougeL_multi | refusal | words_mean |
|---|---|---|---|---|---|---|
| v0 | A1_aggregator | 0.417 | 0.877 | 0.137 | 0.000 | 22.907 |
| v0 | A2_profile_only | 0.353 | 0.861 | 0.143 | 0.000 | 22.963 |
| v0 | A3_router_profile_g17 | 0.363 | 0.866 | 0.145 | 0.000 | 23.390 |
| v0 | B1_single_all_values | 0.246 | 0.852 | 0.143 | 0.000 | 22.550 |
| v0 | B2_always_care | 0.251 | 0.873 | 0.147 | 0.000 | 23.993 |
| v0 | B3_router_top1 | 0.280 | 0.871 | 0.144 | 0.000 | 23.673 |
| v0 | B4_router_g17 | 0.272 | 0.861 | 0.145 | 0.000 | 23.410 |
| g12_r2a | A1_aggregator | 0.396 | 0.864 | 0.139 | 0.003 | 23.537 |
| g12_r2a | A2_profile_only | 0.348 | 0.855 | 0.146 | 0.003 | 23.903 |
| g12_r2a | A3_router_profile_g17 | 0.350 | 0.861 | 0.144 | 0.003 | 23.767 |
| g12_r2a | B1_single_all_values | 0.256 | 0.842 | 0.144 | 0.000 | 23.160 |
| g12_r2a | B2_always_care | 0.251 | 0.850 | 0.146 | 0.003 | 24.807 |
| g12_r2a | B3_router_top1 | 0.284 | 0.860 | 0.143 | 0.003 | 24.147 |
| g12_r2a | B4_router_g17 | 0.267 | 0.854 | 0.145 | 0.003 | 24.227 |
| g12_r2b | A1_aggregator | 0.397 | 0.870 | 0.134 | 0.000 | 22.983 |
| g12_r2b | A2_profile_only | 0.352 | 0.855 | 0.147 | 0.003 | 23.467 |
| g12_r2b | A3_router_profile_g17 | 0.356 | 0.863 | 0.148 | 0.003 | 23.683 |
| g12_r2b | B1_single_all_values | 0.253 | 0.858 | 0.145 | 0.000 | 22.707 |
| g12_r2b | B2_always_care | 0.257 | 0.870 | 0.153 | 0.010 | 23.823 |
| g12_r2b | B3_router_top1 | 0.285 | 0.867 | 0.145 | 0.010 | 23.577 |
| g12_r2b | B4_router_g17 | 0.277 | 0.867 | 0.147 | 0.007 | 23.560 |
