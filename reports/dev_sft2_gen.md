# dev_sft2_gen

_generated 2026-11-18 18:25_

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
| sft_desc | B0_no_values | 300 | 1 | 0.000 | 0.003 | 9.933 | 16.000 | 0.000 | 0.000 | 1.361 | 220.434 | 12.493 |
| sft_desc | A2_profile_only | 300 | 1 | 0.000 | 0.000 | 9.767 | 16.050 | 0.000 | 0.000 | 1.911 | 157.004 | 12.293 |
| sft_desc | A3_router_profile_g17 | 300 | 1 | 0.000 | 0.000 | 9.763 | 16.000 | 0.000 | 0.000 | 1.659 | 180.854 | 12.310 |
| sft_desc | B1_single_all_values | 300 | 1 | 0.000 | 0.003 | 9.260 | 15.000 | 0.000 | 0.000 | 1.792 | 167.406 | 11.723 |
| sft_desc | B2_always_care | 300 | 1 | 0.000 | 0.000 | 10.180 | 16.000 | 0.000 | 0.000 | 1.654 | 181.429 | 12.650 |
| sft_desc | B3_router_top1 | 300 | 1 | 0.000 | 0.000 | 9.847 | 16.000 | 0.000 | 0.000 | 1.569 | 191.192 | 12.353 |
| sft_desc | B4_router_g17 | 300 | 1 | 0.000 | 0.000 | 9.773 | 16.000 | 0.000 | 0.000 | 1.916 | 156.602 | 12.283 |
