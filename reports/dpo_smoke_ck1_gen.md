# dpo_smoke_ck1_gen

_generated 2026-11-25 05:37_

| key | value |
|---|---|
| generator | /content/sft_merged |
| split | dev |
| items | 20 |
| prompt_versions | sft_desc |
| max_tokens | 64 |
| temperature | 0.0 |
| latency_sample | 0 |
| runtime | NVIDIA A100-SXM4-40GB \| bfloat16 |

## Generation summary

| prompt_version | config | items | calls_per_item | empty | refusal | words_mean | words_p95 | over_30_words | thinking_markers | batch_seconds | items_per_second | completion_tokens_mean |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| sft_desc | F_care | 20 | 1 | 0.000 | 0.000 | 10.800 | 16.050 | 0.000 | 0.000 | 0.397 | 50.363 | 13.350 |
| sft_desc | F_fairness | 20 | 1 | 0.000 | 0.000 | 8.100 | 12.100 | 0.000 | 0.000 | 0.352 | 56.839 | 10.550 |
| sft_desc | F_loyalty | 20 | 1 | 0.000 | 0.000 | 10.250 | 16.050 | 0.000 | 0.000 | 0.360 | 55.556 | 12.600 |
| sft_desc | F_authority | 20 | 1 | 0.000 | 0.000 | 10.750 | 16.150 | 0.000 | 0.000 | 0.369 | 54.199 | 13.400 |
| sft_desc | F_sanctity | 20 | 1 | 0.000 | 0.000 | 9.100 | 12.200 | 0.000 | 0.000 | 0.382 | 52.326 | 11.900 |
| sft_desc | A2_profile_only | 20 | 1 | 0.000 | 0.000 | 10.350 | 16.050 | 0.000 | 0.000 | 0.378 | 52.870 | 12.800 |
| sft_desc | A3_router_profile_g17 | 20 | 1 | 0.000 | 0.000 | 10.050 | 16.050 | 0.000 | 0.000 | 0.370 | 53.984 | 12.500 |
| sft_desc | B4_router_g17 | 20 | 1 | 0.000 | 0.000 | 10.100 | 16.000 | 0.000 | 0.000 | 0.356 | 56.105 | 12.600 |
| sft_desc | B0_no_values | 20 | 1 | 0.000 | 0.000 | 11.200 | 16.000 | 0.000 | 0.000 | 0.349 | 57.239 | 13.850 |
