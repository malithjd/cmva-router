# test_steer_sft2_a_gen

_generated 2026-11-28 05:39_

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
| sft_desc | F_care | 1500 | 1 | 0.000 | 0.001 | 10.118 | 17.000 | 0.000 | 0.000 | 36.408 | 41.199 | 12.630 |
| sft_desc | F_fairness | 1500 | 1 | 0.000 | 0.002 | 8.854 | 16.000 | 0.000 | 0.000 | 37.221 | 40.300 | 11.367 |
| sft_desc | F_loyalty | 1500 | 1 | 0.000 | 0.001 | 9.588 | 16.000 | 0.001 | 0.000 | 38.741 | 38.719 | 12.111 |
| sft_desc | F_authority | 1500 | 1 | 0.000 | 0.001 | 9.808 | 16.000 | 0.001 | 0.000 | 38.324 | 39.140 | 12.488 |
| sft_desc | F_sanctity | 1500 | 1 | 0.000 | 0.001 | 9.393 | 16.000 | 0.000 | 0.000 | 44.536 | 33.681 | 12.131 |
