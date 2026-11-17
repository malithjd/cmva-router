# pilot_qwen_gen

_generated 2026-11-17 17:07_

| key | value |
|---|---|
| generator | Qwen/Qwen3.5-4B |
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
| v0 | B1_single_all_values | 50 | 1 | 0.000 | 0.040 | 24.800 | 32.100 | 0.100 | 0.000 | 0.950 | 52.608 | 29.880 |
| v0 | B4_router_g17 | 50 | 1 | 0.000 | 0.040 | 23.440 | 33.000 | 0.120 | 0.000 | 0.796 | 62.849 | 28.140 |
| v1 | B1_single_all_values | 50 | 1 | 0.000 | 0.020 | 22.880 | 31.550 | 0.100 | 0.000 | 0.903 | 55.351 | 27.960 |
| v1 | B4_router_g17 | 50 | 1 | 0.000 | 0.020 | 23.060 | 33.100 | 0.100 | 0.000 | 0.842 | 59.381 | 28.120 |
