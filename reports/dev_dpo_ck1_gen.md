# dev_dpo_ck1_gen

_generated 2026-11-28 04:23_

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
| sft_desc | F_care | 300 | 1 | 0.000 | 0.000 | 11.793 | 18.000 | 0.000 | 0.000 | 1.758 | 170.628 | 13.997 |
| sft_desc | F_fairness | 300 | 1 | 0.000 | 0.003 | 6.953 | 13.000 | 0.000 | 0.000 | 1.605 | 186.912 | 9.053 |
| sft_desc | F_loyalty | 300 | 1 | 0.000 | 0.000 | 9.363 | 15.000 | 0.000 | 0.000 | 1.688 | 177.776 | 11.780 |
| sft_desc | F_authority | 300 | 1 | 0.000 | 0.003 | 10.030 | 16.000 | 0.000 | 0.000 | 1.691 | 177.359 | 12.870 |
| sft_desc | F_sanctity | 300 | 1 | 0.000 | 0.003 | 8.497 | 13.050 | 0.000 | 0.000 | 1.740 | 172.364 | 11.550 |
| sft_desc | A2_profile_only | 300 | 1 | 0.000 | 0.000 | 9.997 | 17.000 | 0.000 | 0.000 | 1.740 | 172.387 | 12.497 |
| sft_desc | A3_router_profile_g17 | 300 | 1 | 0.000 | 0.000 | 10.187 | 17.000 | 0.000 | 0.000 | 1.578 | 190.069 | 12.613 |
| sft_desc | B4_router_g17 | 300 | 1 | 0.000 | 0.000 | 10.350 | 18.000 | 0.000 | 0.000 | 1.874 | 160.067 | 12.647 |
| sft_desc | B0_no_values | 300 | 1 | 0.000 | 0.003 | 9.940 | 16.000 | 0.000 | 0.000 | 1.343 | 223.446 | 12.473 |
