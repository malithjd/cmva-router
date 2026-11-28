# dev_dpo_ck0_gen

_generated 2026-11-28 04:19_

| key | value |
|---|---|
| generator | /content/sft_merged |
| split | dev |
| items | 300 |
| prompt_versions | sft_desc |
| max_tokens | 64 |
| temperature | 0.0 |
| latency_sample | 0 |
| runtime | NVIDIA A100-SXM4-40GB \| bfloat16 |

## Generation summary

| prompt_version | config | items | calls_per_item | empty | refusal | words_mean | words_p95 | over_30_words | thinking_markers | batch_seconds | items_per_second | completion_tokens_mean |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| sft_desc | F_care | 300 | 1 | 0.000 | 0.000 | 10.547 | 16.050 | 0.000 | 0.000 | 1.658 | 180.940 | 13.010 |
| sft_desc | F_fairness | 300 | 1 | 0.000 | 0.003 | 8.090 | 15.050 | 0.000 | 0.000 | 1.665 | 180.146 | 10.453 |
| sft_desc | F_loyalty | 300 | 1 | 0.000 | 0.000 | 8.890 | 14.000 | 0.000 | 0.000 | 1.621 | 185.074 | 11.307 |
| sft_desc | F_authority | 300 | 1 | 0.000 | 0.000 | 9.467 | 16.000 | 0.000 | 0.000 | 1.593 | 188.271 | 12.257 |
| sft_desc | F_sanctity | 300 | 1 | 0.000 | 0.003 | 8.443 | 14.050 | 0.000 | 0.000 | 1.869 | 160.554 | 11.303 |
| sft_desc | A2_profile_only | 300 | 1 | 0.000 | 0.000 | 9.767 | 17.000 | 0.000 | 0.000 | 1.743 | 172.108 | 12.423 |
| sft_desc | A3_router_profile_g17 | 300 | 1 | 0.000 | 0.000 | 9.923 | 18.000 | 0.000 | 0.000 | 1.687 | 177.798 | 12.523 |
| sft_desc | B4_router_g17 | 300 | 1 | 0.000 | 0.000 | 10.190 | 17.050 | 0.000 | 0.000 | 1.911 | 156.995 | 12.790 |
| sft_desc | B0_no_values | 300 | 1 | 0.000 | 0.003 | 9.793 | 16.000 | 0.000 | 0.000 | 1.336 | 224.547 | 12.393 |
