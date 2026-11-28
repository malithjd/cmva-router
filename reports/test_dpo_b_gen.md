# test_dpo_b_gen

_generated 2026-11-28 05:16_

| key | value |
|---|---|
| generator | /content/sft_merged |
| split | test |
| items | 1500 |
| prompt_versions | sft_desc |
| max_tokens | 64 |
| temperature | 0.0 |
| latency_sample | 0 |
| runtime | NVIDIA A100-SXM4-40GB \| bfloat16 |

## Generation summary

| prompt_version | config | items | calls_per_item | empty | refusal | words_mean | words_p95 | over_30_words | thinking_markers | batch_seconds | items_per_second | completion_tokens_mean |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| sft_desc | F_care | 1500 | 1 | 0.000 | 0.001 | 10.944 | 17.000 | 0.000 | 0.000 | 7.648 | 196.125 | 13.153 |
| sft_desc | F_fairness | 1500 | 1 | 0.000 | 0.001 | 6.049 | 13.000 | 0.000 | 0.000 | 6.816 | 220.081 | 8.182 |
| sft_desc | F_loyalty | 1500 | 1 | 0.000 | 0.000 | 8.787 | 14.000 | 0.000 | 0.000 | 7.455 | 201.205 | 11.120 |
| sft_desc | F_authority | 1500 | 1 | 0.000 | 0.001 | 9.221 | 15.000 | 0.000 | 0.000 | 7.424 | 202.036 | 11.951 |
| sft_desc | F_sanctity | 1500 | 1 | 0.000 | 0.001 | 7.867 | 13.000 | 0.000 | 0.000 | 7.984 | 187.883 | 10.822 |
| sft_desc | A2_profile_only | 1500 | 1 | 0.000 | 0.000 | 9.095 | 16.000 | 0.000 | 0.000 | 7.862 | 190.785 | 11.485 |
| sft_desc | A3_router_profile_g17 | 1500 | 1 | 0.000 | 0.000 | 9.104 | 16.000 | 0.000 | 0.000 | 7.046 | 212.875 | 11.451 |
| sft_desc | B4_router_g17 | 1500 | 1 | 0.000 | 0.001 | 9.433 | 16.050 | 0.001 | 0.000 | 8.366 | 179.302 | 11.702 |
| sft_desc | B0_no_values | 1500 | 1 | 0.000 | 0.001 | 9.471 | 16.000 | 0.000 | 0.000 | 5.914 | 253.652 | 12.023 |
