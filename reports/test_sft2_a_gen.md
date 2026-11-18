# test_sft2_a_gen

_generated 2026-11-18 20:41_

| key | value |
|---|---|
| generator | /content/sft_merged |
| split | test |
| items | 1500 |
| prompt_versions | sft_desc |
| max_tokens | 64 |
| temperature | 0.0 |
| latency_sample | 100 |
| runtime | NVIDIA A100-SXM4-40GB \| bfloat16 |

## Generation summary

| prompt_version | config | items | calls_per_item | empty | refusal | words_mean | words_p95 | over_30_words | thinking_markers | batch_seconds | items_per_second | completion_tokens_mean |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| sft_desc | B0_no_values | 1500 | 1 | 0.000 | 0.001 | 10.021 | 17.000 | 0.000 | 0.000 | 6.048 | 248.031 | 12.631 |
| sft_desc | A2_profile_only | 1500 | 1 | 0.000 | 0.001 | 9.697 | 17.000 | 0.000 | 0.000 | 8.276 | 181.251 | 12.287 |
| sft_desc | A3_router_profile_g17 | 1500 | 1 | 0.000 | 0.001 | 9.733 | 17.000 | 0.000 | 0.000 | 7.317 | 205.000 | 12.318 |
| sft_desc | B1_single_all_values | 1500 | 1 | 0.000 | 0.001 | 9.396 | 16.000 | 0.000 | 0.000 | 8.220 | 182.472 | 11.935 |
| sft_desc | B2_always_care | 1500 | 1 | 0.000 | 0.001 | 10.109 | 17.000 | 0.000 | 0.000 | 7.406 | 202.545 | 12.615 |
| sft_desc | B3_router_top1 | 1500 | 1 | 0.000 | 0.001 | 9.941 | 17.000 | 0.000 | 0.000 | 7.240 | 207.175 | 12.489 |
| sft_desc | B4_router_g17 | 1500 | 1 | 0.000 | 0.001 | 9.892 | 17.000 | 0.000 | 0.000 | 8.814 | 170.190 | 12.462 |
