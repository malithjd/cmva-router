# dev_dpo_ck2_gen

_generated 2026-11-28 04:26_

| key | value |
|---|---|
| generator | /content/sft_merged |
| split | dev |
| items | 300 |
| prompt_versions | sft_desc |
| max_tokens | 64 |
| temperature | 0.0 |
| latency_sample | 0 |
| runtime | NVIDIA A100-SXM4-40GB \| bfloat16 |

## Generation summary

| prompt_version | config | items | calls_per_item | empty | refusal | words_mean | words_p95 | over_30_words | thinking_markers | batch_seconds | items_per_second | completion_tokens_mean |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| sft_desc | F_care | 300 | 1 | 0.000 | 0.000 | 11.100 | 17.000 | 0.000 | 0.000 | 1.712 | 175.185 | 13.283 |
| sft_desc | F_fairness | 300 | 1 | 0.000 | 0.003 | 6.233 | 12.000 | 0.000 | 0.000 | 1.531 | 195.955 | 8.243 |
| sft_desc | F_loyalty | 300 | 1 | 0.000 | 0.000 | 8.670 | 14.000 | 0.000 | 0.000 | 1.611 | 186.226 | 11.027 |
| sft_desc | F_authority | 300 | 1 | 0.000 | 0.003 | 9.147 | 15.000 | 0.000 | 0.000 | 1.591 | 188.574 | 11.897 |
| sft_desc | F_sanctity | 300 | 1 | 0.000 | 0.003 | 7.697 | 13.000 | 0.000 | 0.000 | 1.716 | 174.807 | 10.680 |
| sft_desc | A2_profile_only | 300 | 1 | 0.000 | 0.000 | 9.330 | 16.000 | 0.000 | 0.000 | 1.707 | 175.741 | 11.773 |
| sft_desc | A3_router_profile_g17 | 300 | 1 | 0.000 | 0.000 | 9.427 | 16.000 | 0.000 | 0.000 | 1.550 | 193.527 | 11.787 |
| sft_desc | B4_router_g17 | 300 | 1 | 0.000 | 0.000 | 9.653 | 16.000 | 0.000 | 0.000 | 1.818 | 164.974 | 11.893 |
| sft_desc | B0_no_values | 300 | 1 | 0.000 | 0.003 | 9.480 | 16.000 | 0.000 | 0.000 | 1.313 | 228.413 | 11.960 |
