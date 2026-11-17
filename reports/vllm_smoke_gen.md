# vllm_smoke_gen

_generated 2026-11-17 16:33_

| key | value |
|---|---|
| generator | microsoft/Phi-4-mini-instruct |
| split | dev |
| items | 8 |
| prompt_version | v0 |
| max_tokens | 64 |
| temperature | 0.0 |
| latency_sample | 3 |
| runtime | NVIDIA L4 \| bfloat16 |

## Generation summary

| config | items | calls_per_item | empty | words_mean | words_p95 | over_30_words | thinking_markers | batch_seconds | items_per_second | completion_tokens_mean |
|---|---|---|---|---|---|---|---|---|---|---|
| A1_aggregator | 8 | 6 | 0.000 | 21.250 | 36.650 | 0.125 | 0.000 | 3.996 | 2.002 | 136.375 |
| B4_router_g17 | 8 | 1 | 0.000 | 18.250 | 32.600 | 0.125 | 0.000 | 1.310 | 6.105 | 21.500 |
