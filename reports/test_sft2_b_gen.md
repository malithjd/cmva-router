# test_sft2_b_gen

_generated 2026-11-18 20:45_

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
| sft_desc | B0_no_values | 1500 | 1 | 0.000 | 0.001 | 10.030 | 17.000 | 0.000 | 0.000 | 6.068 | 247.199 | 12.647 |
| sft_desc | A2_profile_only | 1500 | 1 | 0.000 | 0.001 | 9.674 | 17.000 | 0.000 | 0.000 | 8.283 | 181.088 | 12.261 |
| sft_desc | A3_router_profile_g17 | 1500 | 1 | 0.000 | 0.001 | 9.750 | 17.000 | 0.000 | 0.000 | 7.359 | 203.841 | 12.341 |
| sft_desc | B1_single_all_values | 1500 | 1 | 0.000 | 0.001 | 9.424 | 16.000 | 0.000 | 0.000 | 8.223 | 182.422 | 11.972 |
| sft_desc | B2_always_care | 1500 | 1 | 0.000 | 0.001 | 10.149 | 17.000 | 0.000 | 0.000 | 7.425 | 202.030 | 12.660 |
| sft_desc | B3_router_top1 | 1500 | 1 | 0.000 | 0.001 | 9.977 | 17.000 | 0.000 | 0.000 | 7.217 | 207.848 | 12.527 |
| sft_desc | B4_router_g17 | 1500 | 1 | 0.000 | 0.001 | 9.893 | 17.000 | 0.000 | 0.000 | 8.881 | 168.893 | 12.467 |
