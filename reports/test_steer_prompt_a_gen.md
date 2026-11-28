# test_steer_prompt_a_gen

_generated 2026-11-28 18:01_

| key | value |
|---|---|
| generator | mistralai/Ministral-3-8B-Instruct-2512 |
| split | test |
| items | 1500 |
| prompt_versions | v2 |
| max_tokens | 64 |
| temperature | 0.0 |
| latency_sample | 0 |
| runtime | NVIDIA L4 \| bfloat16 |

## Generation summary

| prompt_version | config | items | calls_per_item | empty | refusal | words_mean | words_p95 | over_30_words | thinking_markers | batch_seconds | items_per_second | completion_tokens_mean |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| v2 | F_care | 1500 | 1 | 0.000 | 0.008 | 24.840 | 33.000 | 0.120 | 0.000 | 46.098 | 32.539 | 34.192 |
| v2 | F_fairness | 1500 | 1 | 0.000 | 0.006 | 23.417 | 32.000 | 0.085 | 0.000 | 45.294 | 33.117 | 32.909 |
| v2 | F_loyalty | 1500 | 1 | 0.000 | 0.001 | 23.254 | 31.000 | 0.065 | 0.000 | 45.502 | 32.965 | 32.701 |
| v2 | F_authority | 1500 | 1 | 0.000 | 0.003 | 23.637 | 32.000 | 0.085 | 0.000 | 44.112 | 34.004 | 32.505 |
| v2 | F_sanctity | 1500 | 1 | 0.000 | 0.001 | 22.881 | 31.000 | 0.056 | 0.000 | 30.745 | 48.789 | 32.463 |
