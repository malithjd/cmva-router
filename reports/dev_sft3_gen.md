# dev_sft3_gen

_generated 2026-11-18 20:15_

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
| sft_desc | B0_no_values | 300 | 1 | 0.000 | 0.003 | 10.163 | 17.000 | 0.000 | 0.000 | 1.351 | 222.032 | 12.687 |
| sft_desc | A2_profile_only | 300 | 1 | 0.000 | 0.000 | 10.063 | 17.000 | 0.000 | 0.000 | 1.790 | 167.561 | 12.740 |
| sft_desc | A3_router_profile_g17 | 300 | 1 | 0.000 | 0.000 | 10.107 | 18.000 | 0.000 | 0.000 | 1.581 | 189.717 | 12.773 |
| sft_desc | B1_single_all_values | 300 | 1 | 0.000 | 0.003 | 9.790 | 16.000 | 0.000 | 0.000 | 1.765 | 169.944 | 12.357 |
| sft_desc | B2_always_care | 300 | 1 | 0.000 | 0.000 | 10.507 | 17.000 | 0.000 | 0.000 | 1.577 | 190.213 | 13.057 |
| sft_desc | B3_router_top1 | 300 | 1 | 0.000 | 0.000 | 10.270 | 18.000 | 0.000 | 0.000 | 1.537 | 195.167 | 12.893 |
| sft_desc | B4_router_g17 | 300 | 1 | 0.000 | 0.000 | 10.167 | 17.000 | 0.000 | 0.000 | 1.839 | 163.092 | 12.777 |
