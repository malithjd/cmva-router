# p3_baselines_gen

_generated 2026-11-17 17:45_

| key | value |
|---|---|
| generator | mistralai/Ministral-3-8B-Instruct-2512 |
| split | test |
| items | 1500 |
| prompt_versions | v0 |
| max_tokens | 64 |
| temperature | 0.0 |
| latency_sample | 100 |
| runtime | NVIDIA A100-SXM4-40GB \| bfloat16 |

## Generation summary

| prompt_version | config | items | calls_per_item | empty | refusal | words_mean | words_p95 | over_30_words | thinking_markers | batch_seconds | items_per_second | completion_tokens_mean |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| v0 | A1_aggregator | 1500 | 6 | 0.000 | 0.003 | 23.568 | 33.000 | 0.104 | 0.000 | 133.250 | 11.257 | 195.843 |
| v0 | A2_profile_only | 1500 | 1 | 0.000 | 0.003 | 23.522 | 32.000 | 0.081 | 0.000 | 16.937 | 88.566 | 32.963 |
| v0 | B1_single_all_values | 1500 | 1 | 0.000 | 0.003 | 23.357 | 33.000 | 0.102 | 0.000 | 12.705 | 118.061 | 32.911 |
| v0 | B2_always_care | 1500 | 1 | 0.000 | 0.006 | 24.397 | 33.000 | 0.103 | 0.000 | 16.864 | 88.946 | 33.970 |
