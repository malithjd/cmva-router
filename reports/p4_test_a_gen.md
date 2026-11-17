# p4_test_a_gen

_generated 2026-11-17 19:59_

| key | value |
|---|---|
| generator | mistralai/Ministral-3-8B-Instruct-2512 |
| split | test |
| items | 1500 |
| prompt_versions | v2 |
| max_tokens | 64 |
| temperature | 0.0 |
| latency_sample | 100 |
| runtime | NVIDIA A100-SXM4-40GB \| bfloat16 |

## Generation summary

| prompt_version | config | items | calls_per_item | empty | refusal | words_mean | words_p95 | over_30_words | thinking_markers | batch_seconds | items_per_second | completion_tokens_mean |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| v2 | A1_aggregator | 1500 | 6 | 0.000 | 0.001 | 23.692 | 34.000 | 0.110 | 0.000 | 135.239 | 11.092 | 197.912 |
| v2 | A2_profile_only | 1500 | 1 | 0.000 | 0.005 | 24.150 | 33.000 | 0.103 | 0.000 | 17.059 | 87.930 | 33.719 |
| v2 | A3_router_profile_g17 | 1500 | 1 | 0.000 | 0.003 | 24.215 | 33.000 | 0.108 | 0.000 | 13.209 | 113.560 | 33.695 |
| v2 | B1_single_all_values | 1500 | 1 | 0.000 | 0.002 | 24.351 | 34.000 | 0.113 | 0.000 | 20.265 | 74.018 | 34.149 |
| v2 | B2_always_care | 1500 | 1 | 0.000 | 0.007 | 24.846 | 33.050 | 0.114 | 0.000 | 19.488 | 76.972 | 34.296 |
| v2 | B3_router_top1 | 1500 | 1 | 0.000 | 0.005 | 24.418 | 33.000 | 0.111 | 0.000 | 13.654 | 109.858 | 33.769 |
| v2 | B4_router_g17 | 1500 | 1 | 0.000 | 0.004 | 23.933 | 33.000 | 0.092 | 0.000 | 13.949 | 107.531 | 33.395 |
| v2 | B5_router_g17_rag | 1500 | 1 | 0.000 | 0.003 | 21.769 | 30.000 | 0.039 | 0.000 | 37.295 | 40.220 | 30.471 |
