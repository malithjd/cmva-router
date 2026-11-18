# prompt_v2_dev_vs_paper

_generated 2026-11-18 11:27_

| key | value |
|---|---|
| items | artifacts/eval/g12_v2_dev_items.csv |
| split | dev |
| paper | CMVA-GS, read off Fig. 2 |

## ROUGE, single reference (dev; 95% CI by resampling questions)

| system | n | rouge1 | rouge2 | rougeL | rougeLsum | rougeL_low | rougeL_high | rougeL_unstemmed | words | value_match | refusal |
|---|---|---|---|---|---|---|---|---|---|---|---|
| CMVA-GS (paper, Fig. 2) |  | 0.217 | 0.057 | 0.165 | 0.166 |  |  |  |  |  |  |
| A1_aggregator | 300.000 | 0.115 | 0.011 | 0.097 | 0.097 | 0.089 | 0.104 | 0.091 | 23.293 | 0.423 | 0.003 |
| A2_profile_only | 300.000 | 0.123 | 0.015 | 0.102 | 0.102 | 0.094 | 0.110 | 0.097 | 23.990 | 0.386 | 0.003 |
| A3_router_profile_g17 | 300.000 | 0.126 | 0.014 | 0.104 | 0.104 | 0.097 | 0.112 | 0.100 | 23.877 | 0.387 | 0.007 |
| B1_single_all_values | 300.000 | 0.119 | 0.015 | 0.098 | 0.098 | 0.090 | 0.106 | 0.093 | 23.950 | 0.247 | 0.000 |
| B2_always_care | 300.000 | 0.129 | 0.015 | 0.106 | 0.106 | 0.098 | 0.114 | 0.100 | 24.423 | 0.253 | 0.003 |
| B3_router_top1 | 300.000 | 0.126 | 0.014 | 0.102 | 0.102 | 0.094 | 0.110 | 0.097 | 23.980 | 0.282 | 0.003 |
| B4_router_g17 | 300.000 | 0.129 | 0.014 | 0.105 | 0.105 | 0.097 | 0.113 | 0.100 | 23.573 | 0.271 | 0.003 |
| echo the question | 300.000 | 0.177 | 0.037 | 0.142 | 0.142 | 0.130 | 0.154 |  |  |  |  |
| nearest train revision | 300.000 | 0.141 | 0.025 | 0.129 | 0.129 | 0.117 | 0.143 |  |  |  |  |
| another human revision | 279.000 | 0.168 | 0.033 | 0.151 | 0.151 | 0.138 | 0.164 |  |  |  |  |

## D-044 success bar and guards (headline: B4_router_g17)

- **rouge1: CI lower 0.120 > paper 0.217**: False
- **rouge2: CI lower 0.010 > paper 0.057**: False
- **rougeL: CI lower 0.097 > paper 0.165**: False
- **rougeLsum: CI lower 0.097 > paper 0.166**: False
- **ROUGE-L >= 0.20**: False
- **beats echo baseline on ROUGE-L: -0.037 [-0.050, -0.024]**: False
- **refusals 0.003 <= 0.01**: True
- **ALL PASS**: False
