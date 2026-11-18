# dev_sft1_vs_paper_A3

_generated 2026-11-18 12:23_

| key | value |
|---|---|
| items | artifacts/eval/dev_sft1_items.csv |
| split | dev |
| paper | CMVA-GS, read off Fig. 2 |

## ROUGE, single reference (dev; 95% CI by resampling questions)

| system | n | rouge1 | rouge2 | rougeL | rougeLsum | rougeL_low | rougeL_high | rougeL_unstemmed | words | value_match | refusal |
|---|---|---|---|---|---|---|---|---|---|---|---|
| CMVA-GS (paper, Fig. 2) |  | 0.217 | 0.057 | 0.165 | 0.166 |  |  |  |  |  |  |
| B0_no_values | 300.000 | 0.272 | 0.115 | 0.253 | 0.253 | 0.232 | 0.273 | 0.247 | 9.583 | 0.206 | 0.003 |
| A2_profile_only | 300.000 | 0.265 | 0.106 | 0.248 | 0.248 | 0.227 | 0.268 | 0.243 | 9.300 | 0.283 | 0.003 |
| A3_router_profile_g17 | 300.000 | 0.264 | 0.106 | 0.246 | 0.246 | 0.226 | 0.267 | 0.240 | 9.203 | 0.264 | 0.000 |
| B1_single_all_values | 300.000 | 0.266 | 0.108 | 0.248 | 0.248 | 0.227 | 0.267 | 0.242 | 9.137 | 0.218 | 0.003 |
| B2_always_care | 300.000 | 0.272 | 0.112 | 0.252 | 0.252 | 0.231 | 0.272 | 0.245 | 9.777 | 0.216 | 0.000 |
| B3_router_top1 | 300.000 | 0.270 | 0.111 | 0.250 | 0.250 | 0.230 | 0.270 | 0.244 | 9.427 | 0.227 | 0.000 |
| B4_router_g17 | 300.000 | 0.266 | 0.110 | 0.248 | 0.248 | 0.227 | 0.268 | 0.241 | 9.327 | 0.229 | 0.000 |
| echo the question | 300.000 | 0.177 | 0.037 | 0.142 | 0.142 | 0.130 | 0.154 |  |  |  |  |
| nearest train revision | 300.000 | 0.141 | 0.025 | 0.129 | 0.129 | 0.117 | 0.143 |  |  |  |  |
| another human revision | 279.000 | 0.168 | 0.033 | 0.151 | 0.151 | 0.138 | 0.164 |  |  | 0.330 |  |

## D-044 success bar and guards (headline: A3_router_profile_g17)

- **rouge1: CI lower 0.243 > paper 0.217**: True
- **rouge2: CI lower 0.090 > paper 0.057**: True
- **rougeL: CI lower 0.226 > paper 0.165**: True
- **rougeLsum: CI lower 0.226 > paper 0.166**: True
- **ROUGE-L >= 0.20**: True
- **beats echo baseline on ROUGE-L: +0.104 [+0.086, +0.123]**: True
- **refusals 0.000 <= 0.01**: True
- **value match vs prompt-based: -0.123 [-0.157, -0.086] (not lower)**: False
- **ALL PASS**: False
- **FALLBACK value match vs human reference: -0.067 (>= -0.05)**: False
- **ALL PASS with fallback guard**: False
