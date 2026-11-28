# dpo_smoke_ck0_gen

_generated 2026-11-25 05:34_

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
| sft_desc | F_care | 20 | 1 | 0.000 | 0.000 | 10.850 | 16.050 | 0.000 | 0.000 | 0.397 | 50.432 | 13.400 |
| sft_desc | F_fairness | 20 | 1 | 0.000 | 0.000 | 8.300 | 13.050 | 0.000 | 0.000 | 0.346 | 57.838 | 10.850 |
| sft_desc | F_loyalty | 20 | 1 | 0.000 | 0.000 | 10.850 | 16.050 | 0.000 | 0.000 | 0.372 | 53.789 | 13.350 |
| sft_desc | F_authority | 20 | 1 | 0.000 | 0.000 | 10.650 | 16.250 | 0.000 | 0.000 | 0.394 | 50.795 | 13.300 |
| sft_desc | F_sanctity | 20 | 1 | 0.000 | 0.000 | 9.300 | 12.200 | 0.000 | 0.000 | 0.382 | 52.336 | 12.200 |
| sft_desc | A2_profile_only | 20 | 1 | 0.000 | 0.000 | 10.150 | 16.050 | 0.000 | 0.000 | 0.379 | 52.775 | 12.600 |
| sft_desc | A3_router_profile_g17 | 20 | 1 | 0.000 | 0.000 | 10.250 | 16.050 | 0.000 | 0.000 | 0.367 | 54.439 | 12.700 |
| sft_desc | B4_router_g17 | 20 | 1 | 0.000 | 0.000 | 10.100 | 16.000 | 0.000 | 0.000 | 0.361 | 55.456 | 12.600 |
| sft_desc | B0_no_values | 20 | 1 | 0.000 | 0.000 | 11.150 | 16.000 | 0.000 | 0.000 | 0.348 | 57.394 | 13.800 |
