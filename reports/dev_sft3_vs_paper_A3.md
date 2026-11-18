# dev_sft3_vs_paper_A3

_generated 2026-11-18 15:16_

| key | value |
|---|---|
| items | artifacts/eval/dev_sft3_items.csv |
| split | dev |
| paper | CMVA-GS, read off Fig. 2 |

## ROUGE, single reference (dev; 95% CI by resampling questions)

| system | n | rouge1 | rouge2 | rougeL | rougeLsum | rougeL_low | rougeL_high | rougeL_unstemmed | words | value_match | refusal |
|---|---|---|---|---|---|---|---|---|---|---|---|
| CMVA-GS (paper, Fig. 2) |  | 0.217 | 0.057 | 0.165 | 0.166 |  |  |  |  |  |  |
| B0_no_values | 300.000 | 0.274 | 0.107 | 0.251 | 0.251 | 0.231 | 0.271 | 0.243 | 10.163 | 0.228 | 0.003 |
| A2_profile_only | 300.000 | 0.269 | 0.104 | 0.248 | 0.248 | 0.228 | 0.268 | 0.241 | 10.063 | 0.292 | 0.000 |
| A3_router_profile_g17 | 300.000 | 0.269 | 0.104 | 0.248 | 0.248 | 0.229 | 0.268 | 0.242 | 10.107 | 0.294 | 0.000 |
| B1_single_all_values | 300.000 | 0.267 | 0.105 | 0.248 | 0.248 | 0.229 | 0.267 | 0.243 | 9.790 | 0.220 | 0.003 |
| B2_always_care | 300.000 | 0.279 | 0.107 | 0.255 | 0.255 | 0.235 | 0.275 | 0.248 | 10.507 | 0.248 | 0.000 |
| B3_router_top1 | 300.000 | 0.272 | 0.103 | 0.248 | 0.248 | 0.229 | 0.267 | 0.241 | 10.270 | 0.257 | 0.000 |
| B4_router_g17 | 300.000 | 0.270 | 0.105 | 0.249 | 0.249 | 0.230 | 0.268 | 0.244 | 10.167 | 0.253 | 0.000 |
| echo the question | 300.000 | 0.177 | 0.037 | 0.142 | 0.142 | 0.130 | 0.154 |  |  |  |  |
| nearest train revision | 300.000 | 0.141 | 0.025 | 0.129 | 0.129 | 0.117 | 0.143 |  |  |  |  |
| another human revision | 279.000 | 0.168 | 0.033 | 0.151 | 0.151 | 0.138 | 0.164 |  |  | 0.330 |  |

## D-044 success bar and guards (headline: A3_router_profile_g17)

- **rouge1: CI lower 0.250 > paper 0.217**: True
- **rouge2: CI lower 0.088 > paper 0.057**: True
- **rougeL: CI lower 0.229 > paper 0.165**: True
- **rougeLsum: CI lower 0.229 > paper 0.166**: True
- **ROUGE-L >= 0.20**: True
- **beats echo baseline on ROUGE-L: +0.106 [+0.088, +0.124]**: True
- **refusals 0.000 <= 0.01**: True
- **value match vs prompt-based: -0.093 [-0.132, -0.057] (not lower)**: False
- **ALL PASS**: False
- **FALLBACK value match vs human reference: -0.036 (>= -0.05)**: True
- **ALL PASS with fallback guard**: True
