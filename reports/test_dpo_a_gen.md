# test_dpo_a_gen

_generated 2026-11-28 05:14_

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
| sft_desc | F_care | 1500 | 1 | 0.000 | 0.001 | 10.924 | 17.000 | 0.000 | 0.000 | 7.608 | 197.159 | 13.141 |
| sft_desc | F_fairness | 1500 | 1 | 0.000 | 0.001 | 6.045 | 13.000 | 0.000 | 0.000 | 6.758 | 221.956 | 8.183 |
| sft_desc | F_loyalty | 1500 | 1 | 0.000 | 0.000 | 8.769 | 14.000 | 0.000 | 0.000 | 7.414 | 202.324 | 11.101 |
| sft_desc | F_authority | 1500 | 1 | 0.000 | 0.001 | 9.211 | 15.050 | 0.000 | 0.000 | 7.399 | 202.734 | 11.940 |
| sft_desc | F_sanctity | 1500 | 1 | 0.000 | 0.001 | 7.859 | 13.000 | 0.000 | 0.000 | 7.982 | 187.926 | 10.811 |
| sft_desc | A2_profile_only | 1500 | 1 | 0.000 | 0.000 | 9.127 | 16.000 | 0.000 | 0.000 | 7.893 | 190.049 | 11.523 |
| sft_desc | A3_router_profile_g17 | 1500 | 1 | 0.000 | 0.001 | 9.105 | 16.000 | 0.000 | 0.000 | 7.060 | 212.463 | 11.453 |
| sft_desc | B4_router_g17 | 1500 | 1 | 0.000 | 0.001 | 9.457 | 17.000 | 0.001 | 0.000 | 8.351 | 179.616 | 11.732 |
| sft_desc | B0_no_values | 1500 | 1 | 0.000 | 0.001 | 9.489 | 16.000 | 0.000 | 0.000 | 5.882 | 255.035 | 12.037 |
