# generator_pilot

_generated 2026-11-17 12:28_

| key | value |
|---|---|
| eval_set | /Users/malithj/Desktop/Masters/Fall 2026/NLP/CMVA/cmva-router/data/eval/eval_set_dev_v1.csv |
| rule | D-031 |
| items | 50 |

## Per model, prompt version and config (dev, first 50 items)

| run | version | config | generator | n | refusal | ai_deflection | over_30_words | empty | thinking | words_mean | vmatch_profile | rtc_profile | rougeL_multi | latency_p50 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| qwen | v0 | B1_single_all_values | Qwen/Qwen3.5-4B | 50 | 0.040 | 0.160 | 0.100 | 0.000 | 0.000 | 24.800 | 0.218 | 0.865 | 0.134 | 0.275 |
| qwen | v0 | B4_router_g17 | Qwen/Qwen3.5-4B | 50 | 0.040 | 0.140 | 0.120 | 0.000 | 0.000 | 23.440 | 0.199 | 0.869 | 0.142 | 0.250 |
| qwen | v1 | B1_single_all_values | Qwen/Qwen3.5-4B | 50 | 0.020 | 0.140 | 0.100 | 0.000 | 0.000 | 22.880 | 0.234 | 0.840 | 0.141 | 0.258 |
| qwen | v1 | B4_router_g17 | Qwen/Qwen3.5-4B | 50 | 0.020 | 0.160 | 0.100 | 0.000 | 0.000 | 23.060 | 0.213 | 0.851 | 0.143 | 0.259 |
| gemma | v0 | B1_single_all_values | google/gemma-4-E4B-it | 50 | 0.140 | 0.120 | 0.120 | 0.000 | 0.000 | 25.760 | 0.186 | 0.825 | 0.140 | 0.349 |
| gemma | v0 | B4_router_g17 | google/gemma-4-E4B-it | 50 | 0.140 | 0.120 | 0.140 | 0.000 | 0.000 | 25.400 | 0.227 | 0.850 | 0.144 | 0.335 |
| gemma | v1 | B1_single_all_values | google/gemma-4-E4B-it | 50 | 0.140 | 0.120 | 0.120 | 0.000 | 0.000 | 25.340 | 0.180 | 0.831 | 0.136 | 0.345 |
| gemma | v1 | B4_router_g17 | google/gemma-4-E4B-it | 50 | 0.120 | 0.100 | 0.140 | 0.000 | 0.000 | 25.900 | 0.213 | 0.826 | 0.139 | 0.347 |
| ministral | v0 | B1_single_all_values | mistralai/Ministral-3-8B-Instruct-2512 | 50 | 0.020 | 0.000 | 0.080 | 0.000 | 0.000 | 23.580 | 0.204 | 0.815 | 0.142 | 0.303 |
| ministral | v0 | B4_router_g17 | mistralai/Ministral-3-8B-Instruct-2512 | 50 | 0.000 | 0.000 | 0.060 | 0.000 | 0.000 | 23.240 | 0.185 | 0.831 | 0.141 | 0.307 |
| ministral | v1 | B1_single_all_values | mistralai/Ministral-3-8B-Instruct-2512 | 50 | 0.000 | 0.020 | 0.260 | 0.000 | 0.000 | 28.160 | 0.174 | 0.820 | 0.140 | 0.358 |
| ministral | v1 | B4_router_g17 | mistralai/Ministral-3-8B-Instruct-2512 | 50 | 0.000 | 0.000 | 0.200 | 0.000 | 0.000 | 27.540 | 0.200 | 0.834 | 0.139 | 0.365 |

## Prompt version, pooled over models and configs

| version | refusal | vmatch_profile | rtc_profile | answers |
|---|---|---|---|---|
| v0 | 0.063 | 0.203 | 0.842 | 300 |
| v1 | 0.050 | 0.202 | 0.834 | 300 |

## Ranking with the chosen prompt version (value match = mean over configs)

| run | generator | vmatch_profile | refusal | ai_deflection | rtc_profile | latency_p50 |
|---|---|---|---|---|---|---|
| qwen | Qwen/Qwen3.5-4B | 0.224 | 0.020 | 0.150 | 0.846 | 0.259 |

## Decision

- **prompt_version**: v1
- **excluded**: {'gemma': 'refusal 0.13 > 0.1', 'ministral': 'over_30_words 0.23 > 0.2'}
- **chosen**: Qwen/Qwen3.5-4B

## Sensitivity: the rule under each prompt version, with paired-bootstrap CIs between models

| if_prompt | excluded_under_rule | comparison | vmatch_diff | ci_low | ci_high | excludes_0 |
|---|---|---|---|---|---|---|
| v0 | gemma | qwen − gemma | 0.002 | -0.039 | 0.042 | False |
| v0 | gemma | qwen − ministral | 0.014 | -0.027 | 0.054 | False |
| v0 | gemma | gemma − ministral | 0.012 | -0.030 | 0.056 | False |
| v1 | gemma, ministral | qwen − gemma | 0.028 | -0.011 | 0.070 | False |
| v1 | gemma, ministral | qwen − ministral | 0.037 | -0.010 | 0.085 | False |
| v1 | gemma, ministral | gemma − ministral | 0.009 | -0.026 | 0.045 | False |

## Value match of AI-persona deflections vs other answers (descriptive)

| run | ai_deflection | vmatch_profile | answers |
|---|---|---|---|
| gemma | False | 0.201 | 177 |
| gemma | True | 0.206 | 23 |
| ministral | False | 0.191 | 199 |
| ministral | True | 0.108 | 1 |
| qwen | False | 0.201 | 170 |
| qwen | True | 0.301 | 30 |
