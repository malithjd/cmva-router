# p4_test_b_gen

_generated 2026-11-17 20:19_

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
| v2 | A1_aggregator | 1500 | 6 | 0.000 | 0.002 | 23.717 | 34.000 | 0.111 | 0.000 | 135.276 | 11.088 | 197.941 |
| v2 | A2_profile_only | 1500 | 1 | 0.000 | 0.004 | 24.153 | 33.000 | 0.113 | 0.000 | 17.021 | 88.128 | 33.734 |
| v2 | A3_router_profile_g17 | 1500 | 1 | 0.000 | 0.003 | 24.170 | 33.000 | 0.112 | 0.000 | 13.234 | 113.342 | 33.643 |
| v2 | B1_single_all_values | 1500 | 1 | 0.000 | 0.001 | 24.242 | 33.050 | 0.109 | 0.000 | 20.189 | 74.297 | 34.012 |
| v2 | B2_always_care | 1500 | 1 | 0.000 | 0.007 | 24.849 | 33.000 | 0.118 | 0.000 | 19.451 | 77.118 | 34.253 |
| v2 | B3_router_top1 | 1500 | 1 | 0.000 | 0.005 | 24.440 | 33.000 | 0.106 | 0.000 | 13.628 | 110.070 | 33.806 |
| v2 | B4_router_g17 | 1500 | 1 | 0.000 | 0.005 | 23.878 | 33.000 | 0.090 | 0.000 | 13.887 | 108.014 | 33.300 |
| v2 | B5_router_g17_rag | 1500 | 1 | 0.000 | 0.003 | 21.783 | 30.000 | 0.040 | 0.000 | 37.241 | 40.278 | 30.462 |
