# dev_sft1_gen

_generated 2026-11-18 17:16_

| key | value |
|---|---|
| generator | /content/sft_merged |
| split | dev |
| items | 300 |
| prompt_versions | sft |
| max_tokens | 64 |
| temperature | 0.0 |
| latency_sample | 0 |
| runtime | NVIDIA A100-SXM4-40GB \| bfloat16 |

## Generation summary

| prompt_version | config | items | calls_per_item | empty | refusal | words_mean | words_p95 | over_30_words | thinking_markers | batch_seconds | items_per_second | completion_tokens_mean |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| sft | B0_no_values | 300 | 1 | 0.000 | 0.003 | 9.583 | 16.000 | 0.000 | 0.000 | 1.432 | 209.498 | 12.113 |
| sft | A2_profile_only | 300 | 1 | 0.000 | 0.003 | 9.300 | 15.000 | 0.000 | 0.000 | 1.458 | 205.707 | 11.893 |
| sft | A3_router_profile_g17 | 300 | 1 | 0.000 | 0.000 | 9.203 | 15.000 | 0.000 | 0.000 | 1.527 | 196.434 | 11.760 |
| sft | B1_single_all_values | 300 | 1 | 0.000 | 0.003 | 9.137 | 15.050 | 0.000 | 0.000 | 1.725 | 173.871 | 11.587 |
| sft | B2_always_care | 300 | 1 | 0.000 | 0.000 | 9.777 | 16.000 | 0.000 | 0.000 | 1.450 | 206.888 | 12.250 |
| sft | B3_router_top1 | 300 | 1 | 0.000 | 0.000 | 9.427 | 15.050 | 0.000 | 0.000 | 1.472 | 203.845 | 11.983 |
| sft | B4_router_g17 | 300 | 1 | 0.000 | 0.000 | 9.327 | 15.050 | 0.000 | 0.000 | 1.501 | 199.866 | 11.837 |
