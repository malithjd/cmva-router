# dev_sft2_vs_paper_A3

_generated 2026-11-18 13:26_

| key | value |
|---|---|
| items | artifacts/eval/dev_sft2_items.csv |
| split | dev |
| paper | CMVA-GS, read off Fig. 2 |

## ROUGE, single reference (dev; 95% CI by resampling questions)

| system | n | rouge1 | rouge2 | rougeL | rougeLsum | rougeL_low | rougeL_high | rougeL_unstemmed | words | value_match | refusal |
|---|---|---|---|---|---|---|---|---|---|---|---|
| CMVA-GS (paper, Fig. 2) |  | 0.217 | 0.057 | 0.165 | 0.166 |  |  |  |  |  |  |
| B0_no_values | 300.000 | 0.268 | 0.108 | 0.250 | 0.250 | 0.230 | 0.270 | 0.242 | 9.933 | 0.239 | 0.003 |
| A2_profile_only | 300.000 | 0.271 | 0.109 | 0.252 | 0.252 | 0.232 | 0.272 | 0.246 | 9.767 | 0.286 | 0.000 |
| A3_router_profile_g17 | 300.000 | 0.273 | 0.112 | 0.254 | 0.254 | 0.233 | 0.273 | 0.247 | 9.763 | 0.283 | 0.000 |
| B1_single_all_values | 300.000 | 0.259 | 0.100 | 0.243 | 0.243 | 0.224 | 0.261 | 0.237 | 9.260 | 0.218 | 0.003 |
| B2_always_care | 300.000 | 0.269 | 0.103 | 0.249 | 0.249 | 0.230 | 0.270 | 0.242 | 10.180 | 0.220 | 0.000 |
| B3_router_top1 | 300.000 | 0.267 | 0.105 | 0.248 | 0.248 | 0.228 | 0.269 | 0.241 | 9.847 | 0.234 | 0.000 |
| B4_router_g17 | 300.000 | 0.261 | 0.103 | 0.242 | 0.242 | 0.223 | 0.261 | 0.235 | 9.773 | 0.244 | 0.000 |
| echo the question | 300.000 | 0.177 | 0.037 | 0.142 | 0.142 | 0.130 | 0.154 |  |  |  |  |
| nearest train revision | 300.000 | 0.141 | 0.025 | 0.129 | 0.129 | 0.117 | 0.143 |  |  |  |  |
| another human revision | 279.000 | 0.168 | 0.033 | 0.151 | 0.151 | 0.138 | 0.164 |  |  | 0.330 |  |

## D-044 success bar and guards (headline: A3_router_profile_g17)

- **rouge1: CI lower 0.252 > paper 0.217**: True
- **rouge2: CI lower 0.095 > paper 0.057**: True
- **rougeL: CI lower 0.233 > paper 0.165**: True
- **rougeLsum: CI lower 0.233 > paper 0.166**: True
- **ROUGE-L >= 0.20**: True
- **beats echo baseline on ROUGE-L: +0.112 [+0.093, +0.129]**: True
- **refusals 0.000 <= 0.01**: True
- **value match vs prompt-based: -0.104 [-0.141, -0.065] (not lower)**: False
- **ALL PASS**: False
- **FALLBACK value match vs human reference: -0.047 (>= -0.05)**: True
- **ALL PASS with fallback guard**: True
