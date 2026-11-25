# dev_steer_prompt_gen

_generated 2026-11-25 01:55_

| key | value |
|---|---|
| generator | mistralai/Ministral-3-8B-Instruct-2512 |
| split | dev |
| items | 300 |
| prompt_versions | v2 |
| max_tokens | 64 |
| temperature | 0.0 |
| latency_sample | 0 |
| runtime | NVIDIA A100-SXM4-40GB \| bfloat16 |

## Generation summary

| prompt_version | config | items | calls_per_item | empty | refusal | words_mean | words_p95 | over_30_words | thinking_markers | batch_seconds | items_per_second | completion_tokens_mean |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| v2 | F_care | 300 | 1 | 0.000 | 0.003 | 24.517 | 34.000 | 0.117 | 0.000 | 4.002 | 74.958 | 33.830 |
| v2 | F_fairness | 300 | 1 | 0.000 | 0.000 | 23.277 | 32.050 | 0.073 | 0.000 | 3.942 | 76.112 | 32.560 |
| v2 | F_loyalty | 300 | 1 | 0.000 | 0.003 | 23.197 | 31.000 | 0.067 | 0.000 | 3.867 | 77.586 | 32.210 |
| v2 | F_authority | 300 | 1 | 0.000 | 0.000 | 23.420 | 33.000 | 0.103 | 0.000 | 3.845 | 78.026 | 32.000 |
| v2 | F_sanctity | 300 | 1 | 0.000 | 0.000 | 22.203 | 31.000 | 0.053 | 0.000 | 2.643 | 113.493 | 31.440 |
| v2 | A1F_care | 300 | 6 | 0.000 | 0.003 | 22.853 | 32.000 | 0.077 | 0.000 | 19.151 | 15.665 | 194.363 |
| v2 | A1F_fairness | 300 | 6 | 0.000 | 0.000 | 22.643 | 34.000 | 0.080 | 0.000 | 19.240 | 15.593 | 193.153 |
| v2 | A1F_loyalty | 300 | 6 | 0.000 | 0.000 | 22.950 | 34.000 | 0.110 | 0.000 | 19.223 | 15.606 | 194.113 |
| v2 | A1F_authority | 300 | 6 | 0.000 | 0.000 | 22.150 | 33.000 | 0.070 | 0.000 | 19.243 | 15.590 | 193.270 |
| v2 | A1F_sanctity | 300 | 6 | 0.000 | 0.000 | 22.163 | 31.050 | 0.067 | 0.000 | 19.308 | 15.538 | 193.603 |
