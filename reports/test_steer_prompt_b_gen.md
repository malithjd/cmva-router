# test_steer_prompt_b_gen

_generated 2026-11-28 18:20_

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
| v2 | F_care | 1500 | 1 | 0.000 | 0.008 | 24.825 | 33.000 | 0.118 | 0.000 | 45.000 | 33.334 | 34.179 |
| v2 | F_fairness | 1500 | 1 | 0.000 | 0.006 | 23.484 | 32.000 | 0.088 | 0.000 | 46.511 | 32.250 | 32.966 |
| v2 | F_loyalty | 1500 | 1 | 0.000 | 0.001 | 23.264 | 31.000 | 0.068 | 0.000 | 46.609 | 32.182 | 32.681 |
| v2 | F_authority | 1500 | 1 | 0.000 | 0.003 | 23.647 | 32.000 | 0.085 | 0.000 | 44.954 | 33.368 | 32.519 |
| v2 | F_sanctity | 1500 | 1 | 0.000 | 0.001 | 22.861 | 31.000 | 0.054 | 0.000 | 31.026 | 48.347 | 32.443 |
