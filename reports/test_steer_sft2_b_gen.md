# test_steer_sft2_b_gen

_generated 2026-11-28 05:44_

| key | value |
|---|---|
| generator | /content/sft_merged |
| split | test |
| items | 1500 |
| prompt_versions | sft_desc |
| max_tokens | 64 |
| temperature | 0.0 |
| latency_sample | 0 |
| runtime | NVIDIA L4 \| bfloat16 |

## Generation summary

| prompt_version | config | items | calls_per_item | empty | refusal | words_mean | words_p95 | over_30_words | thinking_markers | batch_seconds | items_per_second | completion_tokens_mean |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| sft_desc | F_care | 1500 | 1 | 0.000 | 0.001 | 10.125 | 17.000 | 0.000 | 0.000 | 37.889 | 39.589 | 12.626 |
| sft_desc | F_fairness | 1500 | 1 | 0.000 | 0.002 | 8.867 | 16.000 | 0.000 | 0.000 | 38.148 | 39.320 | 11.371 |
| sft_desc | F_loyalty | 1500 | 1 | 0.000 | 0.001 | 9.605 | 16.000 | 0.001 | 0.000 | 39.941 | 37.556 | 12.122 |
| sft_desc | F_authority | 1500 | 1 | 0.000 | 0.001 | 9.819 | 17.000 | 0.001 | 0.000 | 38.453 | 39.008 | 12.505 |
| sft_desc | F_sanctity | 1500 | 1 | 0.000 | 0.001 | 9.379 | 16.000 | 0.001 | 0.000 | 45.461 | 32.995 | 12.115 |
