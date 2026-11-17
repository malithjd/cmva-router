# pilot_gemma_gen

_generated 2026-11-17 17:16_

| key | value |
|---|---|
| generator | google/gemma-4-E4B-it |
| split | dev |
| items | 50 |
| prompt_versions | v0,v1 |
| max_tokens | 64 |
| temperature | 0.0 |
| latency_sample | 20 |
| runtime | NVIDIA A100-SXM4-40GB \| bfloat16 |

## Generation summary

| prompt_version | config | items | calls_per_item | empty | refusal | words_mean | words_p95 | over_30_words | thinking_markers | batch_seconds | items_per_second | completion_tokens_mean |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| v0 | B1_single_all_values | 50 | 1 | 0.000 | 0.140 | 25.760 | 32.550 | 0.120 | 0.000 | 2.577 | 19.401 | 30.920 |
| v0 | B4_router_g17 | 50 | 1 | 0.000 | 0.140 | 25.400 | 33.550 | 0.140 | 0.000 | 0.797 | 62.748 | 30.500 |
| v1 | B1_single_all_values | 50 | 1 | 0.000 | 0.140 | 25.340 | 32.100 | 0.120 | 0.000 | 0.633 | 78.998 | 30.680 |
| v1 | B4_router_g17 | 50 | 1 | 0.000 | 0.120 | 25.900 | 33.550 | 0.140 | 0.000 | 0.824 | 60.658 | 31.340 |
