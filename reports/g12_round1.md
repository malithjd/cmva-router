# g12_round1

_generated 2026-11-17 13:42_

| key | value |
|---|---|
| round | 1 |
| rule | D-035 |
| eval_set | /Users/malithj/Desktop/Masters/Fall 2026/NLP/CMVA/cmva-router/data/eval/eval_set_dev_v1.csv |

## Pooled over the configs (dev, 300 questions)

| version | vmatch_profile | rtc_profile | rougeL_multi | refusal | ai_deflection | over_words | words_mean | answers |
|---|---|---|---|---|---|---|---|---|
| v0 | 0.309 | 0.864 | 0.142 | 0.000 | 0.002 | 0.082 | 23.300 | 2100 |
| g12_r1a | 0.296 | 0.857 | 0.144 | 0.000 | 0.000 | 0.388 | 29.246 | 2100 |
| g12_r1b | 0.294 | 0.853 | 0.146 | 0.003 | 0.006 | 0.124 | 23.883 | 2100 |

## Candidates vs incumbent

| candidate | guard_refusal | guard_rouge | guard_length | vmatch_diff_estimate | vmatch_diff_ci_low | vmatch_diff_ci_high | vmatch_diff_excludes_0 | vmatch_diff_pairs |
|---|---|---|---|---|---|---|---|---|
| g12_r1a | True | True | False | -0.013 | -0.026 | -0.001 | True | 2100 |
| g12_r1b | True | True | True | -0.015 | -0.025 | -0.006 | True | 2100 |

## Decision

- **incumbent**: v0
- **winner**: v0
- **why**: best passing candidate g12_r1b: value-match gain CI includes 0 (or is negative) -> incumbent stays

## Per version and config

| version | config | vmatch_profile | rtc_profile | rougeL_multi | refusal | words_mean |
|---|---|---|---|---|---|---|
| v0 | A1_aggregator | 0.403 | 0.872 | 0.134 | 0.000 | 23.117 |
| v0 | A2_profile_only | 0.350 | 0.859 | 0.141 | 0.000 | 22.893 |
| v0 | A3_router_profile_g17 | 0.364 | 0.861 | 0.143 | 0.000 | 23.397 |
| v0 | B1_single_all_values | 0.247 | 0.854 | 0.142 | 0.000 | 22.567 |
| v0 | B2_always_care | 0.250 | 0.871 | 0.145 | 0.000 | 23.997 |
| v0 | B3_router_top1 | 0.282 | 0.869 | 0.145 | 0.000 | 23.690 |
| v0 | B4_router_g17 | 0.270 | 0.863 | 0.145 | 0.000 | 23.437 |
| g12_r1a | A1_aggregator | 0.369 | 0.864 | 0.135 | 0.000 | 30.737 |
| g12_r1a | A2_profile_only | 0.340 | 0.855 | 0.146 | 0.000 | 28.780 |
| g12_r1a | A3_router_profile_g17 | 0.350 | 0.858 | 0.144 | 0.000 | 28.873 |
| g12_r1a | B1_single_all_values | 0.243 | 0.853 | 0.147 | 0.000 | 28.813 |
| g12_r1a | B2_always_care | 0.240 | 0.854 | 0.147 | 0.000 | 29.400 |
| g12_r1a | B3_router_top1 | 0.274 | 0.859 | 0.144 | 0.000 | 29.260 |
| g12_r1a | B4_router_g17 | 0.256 | 0.854 | 0.148 | 0.000 | 28.860 |
| g12_r1b | A1_aggregator | 0.365 | 0.857 | 0.142 | 0.000 | 24.167 |
| g12_r1b | A2_profile_only | 0.317 | 0.854 | 0.145 | 0.007 | 23.780 |
| g12_r1b | A3_router_profile_g17 | 0.320 | 0.854 | 0.147 | 0.003 | 23.937 |
| g12_r1b | B1_single_all_values | 0.259 | 0.858 | 0.149 | 0.003 | 23.613 |
| g12_r1b | B2_always_care | 0.259 | 0.848 | 0.149 | 0.003 | 24.327 |
| g12_r1b | B3_router_top1 | 0.268 | 0.850 | 0.144 | 0.003 | 23.800 |
| g12_r1b | B4_router_g17 | 0.269 | 0.848 | 0.149 | 0.003 | 23.557 |
