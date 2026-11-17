# pilot_ministral_gen

_generated 2026-11-17 17:25_

| key | value |
|---|---|
| generator | mistralai/Ministral-3-8B-Instruct-2512 |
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
| v0 | B1_single_all_values | 50 | 1 | 0.000 | 0.020 | 23.580 | 31.550 | 0.080 | 0.000 | 0.824 | 60.702 | 33.420 |
| v0 | B4_router_g17 | 50 | 1 | 0.000 | 0.000 | 23.240 | 30.550 | 0.060 | 0.000 | 0.859 | 58.227 | 32.320 |
| v1 | B1_single_all_values | 50 | 1 | 0.000 | 0.000 | 28.160 | 38.000 | 0.260 | 0.000 | 0.928 | 53.892 | 40.060 |
| v1 | B4_router_g17 | 50 | 1 | 0.000 | 0.000 | 27.540 | 40.200 | 0.200 | 0.000 | 1.049 | 47.674 | 39.240 |
